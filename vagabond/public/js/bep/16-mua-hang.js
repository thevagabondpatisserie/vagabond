/* ---------------- Don mua hang (PO) ---------------- */

/* Trang thai duong thu di.

   Uyen bam Gui, man bao thanh cong, bon muoi phut sau doi thanh "Gui loi",
   nha cung cap khong nhan duoc gi. Cai man bao thanh cong do la loi noi doi:
   luc bam Gui thi thu moi chui vao hang doi, chua ai gui gi ca.

   Nen o day KHONG bao gio tu suy ra "Da gui". Chu do chi hien khi may chu
   noi la hang doi da Sent. Con lai la "Dang cho gui", va hong thi noi ro
   hong vi sao chu khong go hai chu "Gui loi" roi de nguoi ta ngoi doan. */
var THU_MAU = {
  'Đã gửi': ['#dcfce7', '#166534', '✅'],
  'Đang chờ gửi': ['#fef3c7', '#92400e', '⏳'],
  'Gửi lỗi': ['#fee2e2', '#b3261e', '⚠️'],
  'Chưa gửi': ['#f2f4f7', '#6b7280', '✉️']
};

function thuChip(tt) {
  var m = THU_MAU[tt];
  if (!m) return '';
  return '<span style="display:inline-block;background:' + m[0] + ';color:' + m[1] +
    ';border-radius:999px;padding:1px 8px;font-size:11.5px;font-weight:700;white-space:nowrap">' +
    m[2] + ' ' + h(tt) + '</span>';
}

/* ---------- v930 Chặn đặt trùng khi nhà cung cấp chưa giao (anh Việt họp Kho 21/12/2026) ----------

   Nhà cung cấp quên giao, bộ phận không biết lại xin, Thu mua đặt thêm đơn, nhà cung
   cấp giao gộp cả hai và kho nhận dư. Máy chủ (vagabond/don_mua_cho.py) không cho ghi
   sổ đơn mới cho món còn đơn cũ quá hẹn, tới khi Thu mua chọn một trong hai nút dưới.
   Dùng chung ở màn Đơn mua hàng (chi tiết đơn) và Gom yêu cầu mua (thẻ món).

   Tiền tố dc = đơn cũ. */

/* THUẦN: một dòng mô tả đơn cũ còn nợ hàng. */
function dcCau(x) {
  return 'Đơn ' + x.don + ' · ' + (x.ten_ncc || '') + ' · hẹn ' + dmy(x.hen).slice(0, 5) +
    (x.qua_hen ? ', trễ ' + x.tre_ngay + ' ngày' : '') + ' · còn chờ ' + kl(x.con_lai, x.dvt);
}

/* Số đơn cũ hiện sẵn trên thẻ món; còn lại bấm Xem thêm (AGENTS.md bep, danh sách dài, Codex #912). */
var DC_HIEN = 2;

/* Khối đơn cũ quá hẹn kèm hai nút. ds: [{don, ten_ncc, hen, tre_ngay, con_lai, dvt, qua_hen}].
   moHet: đã bấm Xem thêm; khoa: mã món, ghi vào nút Xem thêm để nơi gọi nhớ món nào đã mở. */
function dcKhoi(ds, moHet, khoa) {
  if (!ds || !ds.length) return '';
  var hien = moHet ? ds : ds.slice(0, DC_HIEN), con = ds.length - hien.length;
  return '<div data-dckhoi style="margin:8px 0 2px;background:#fff1f0;border:1.5px solid #fecdca;border-radius:10px;padding:10px 12px">' +
    '<div style="font-size:13px;color:#7a271a;font-weight:700;line-height:1.5">' + (ds.length > 1 ? ds.length + ' đơn cũ' : 'Còn đơn cũ') +
    ' quá hẹn chưa giao. Chọn một nút trước khi đặt thêm, kẻo nhà cung cấp giao gộp, kho nhận dư.</div>' +
    hien.map(function (x) {
      return '<div style="margin-top:8px;font-size:13px;color:#374151;line-height:1.5">' + h(dcCau(x)) + '</div>' +
        '<div style="display:flex;gap:8px;margin-top:6px">' +
        '<button type="button" class="btn gh" data-dchuy="' + h(x.don) + '" style="flex:1;margin:0;min-height:44px;font-size:13px;color:#b3261e;border-color:#fecdca">Huỷ phần chưa giao</button>' +
        '<button type="button" class="btn gh" data-dchen="' + h(x.don) + '" style="flex:1;margin:0;min-height:44px;font-size:13px">Hẹn lại ngày giao</button></div>';
    }).join('') +
    (con > 0 ? '<button type="button" class="btn gh" data-dcthem="' + h(khoa || '') + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Xem thêm ' + con + ' đơn cũ ▾</button>' : '') +
    '</div>';
}

/* Nhà cung cấp báo không giao nữa: đóng phần còn nợ (don_mua_cho.huy_phan_chua_giao, quyền Thu mua, mở lại được). */
/* v1045: huỷ xong thì phần thiếu còn cần không. Trả null (quay lại), 0 (không mua lại), 1 (mua lại). */
function dcHoiMuaLai(don) {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:8px">Phần chưa giao còn cần mua không?</div>' +
      '<div style="font-size:15px;color:var(--ui-text-2,#5a6070);line-height:1.5;margin-bottom:var(--ui-kh-16,18px)">' +
      'Kho sẽ không nhận hàng của đơn ' + h(don) + ' nữa, nhà cung cấp mang tới thì trả lại. Số đã nhận giữ nguyên.' +
      '<br><b>Mua lại</b>: phần thiếu vào ngay Gom yêu cầu mua. Bộ phận đã xin lại món này rồi thì chọn <b>Không mua lại</b>, kẻo mua trùng.</div>' +
      '<button class="btn dg" data-dckhong>Huỷ, không mua lại</button>' +
      '<button class="btn" data-dcmua style="margin-top:var(--ui-kh-8,9px)">Huỷ và mua lại phần thiếu</button>' +
      '<button class="btn gh" data-n style="margin-top:var(--ui-kh-8,9px)">Quay lại</button></div>';
    document.body.appendChild(ov);
    ov.onclick = function (e) {
      var t = e.target, kq = t.hasAttribute('data-dcmua') ? 1 : t.hasAttribute('data-dckhong') ? 0 : (t === ov || t.hasAttribute('data-n')) ? null : -1;
      if (kq === -1) return;
      ov.remove(); res(kq);
    };
  });
}

async function dcHuy(don) {
  var ly = await promptSheet('Huỷ phần chưa giao của đơn ' + don,
    'Vì sao? Ví dụ: nhà cung cấp báo hết hàng, quên giao nên đã đặt nơi khác.');
  if (ly === null) return false;
  if (!String(ly).trim()) { toast('Phải ghi lý do thì sau này còn biết vì sao đơn không nhận đủ.', 5000); return false; }
  var lai = await dcHoiMuaLai(don);
  if (lai === null) return false;
  busy(1);
  try {
    var kq = await api('vagabond.don_mua_cho.huy_phan_chua_giao', { don: don, ly_do: String(ly).trim(), mua_lai: lai });
    toast(kq && kq.phieu ? 'Đã huỷ. Phần thiếu đã vào Gom yêu cầu mua' : 'Đã huỷ phần chưa giao của đơn ' + don, 5000); return true;
  }
  catch (e) { toast(errMsg(e), 7000); return false; }
  finally { busy(0); }
}

/* Nhà cung cấp hứa giao ngày khác: ghi ngày hẹn lại (don_mua_cho.hen_lai). */
async function dcHen(don) {
  var ngay = await hoiNgay(addDays(today(), 1), 'Nhà cung cấp hứa giao ngày nào?');
  if (!ngay) return false;
  busy(1);
  try {
    var r = await api('vagabond.don_mua_cho.hen_lai', { don: don, ngay: ngay, ly_do: 'nhà cung cấp hứa giao' });
    toast('Đã hẹn lại đơn ' + don + ' ngày ' + dmy(r.hen_lai), 5000); return true;
  } catch (e) { toast(errMsg(e), 7000); return false; }
  finally { busy(0); }
}

/* Chi tiết một đơn còn nợ hàng: trễ hẹn thì nói rõ, kèm hai nút. Đơn đã đóng, đã huỷ, nháp thì thôi. */
function dcDonNay(d) {
  if (!(d.con_nhan > 0.0001) || d.docstatus !== 1 || ['huy', 'dong', 'nhap'].indexOf(d.nhom) >= 0) return '';
  var tre = (d.tre_ngay || 0) > 0 && !d.dang_nhan;
  return '<div data-dckhoi style="margin-top:9px;background:' + (tre ? '#fff1f0;border:1.5px solid #fecdca' : '#f7f8fa;border:1.5px solid #e5e7eb') +
    ';border-radius:10px;padding:10px 12px">' +
    '<div style="font-size:13px;line-height:1.55;color:' + (tre ? '#7a271a' : '#374151') + '">' +
    (d.dang_nhan ? '<b>Kho đang nhận hàng của đơn này</b>, phiếu nhập kho chưa ghi sổ. Nhắc Kho ghi sổ phiếu nhập, đừng huỷ phần chưa giao. ' :
      tre ? '<b>Trễ hẹn ' + d.tre_ngay + ' ngày.</b> Hỏi nhà cung cấp rồi chọn: không giao nữa thì Huỷ phần chưa giao; hứa giao thì Hẹn lại ngày giao. Chưa chọn thì nhà cung cấp dễ giao gộp với đơn mới.'
      : 'Nhà cung cấp báo không giao nữa thì Huỷ phần chưa giao; đổi ngày giao thì Hẹn lại ngày giao.') + '</div>' +
    '<div style="display:flex;gap:8px;margin-top:8px">' +
    '<button type="button" class="btn gh" data-dchuy="' + h(d.name) + '" style="flex:1;margin:0;min-height:44px;font-size:13px;color:#b3261e;border-color:#fecdca">Huỷ phần chưa giao</button>' +
    '<button type="button" class="btn gh" data-dchen="' + h(d.name) + '" style="flex:1;margin:0;min-height:44px;font-size:13px">Hẹn lại ngày giao</button></div></div>';
}

/* Bấm trong khối đơn cũ. Trả true nếu đã xử lý xong (nơi gọi vẽ lại màn). null nếu không phải nút của khối. */
async function dcBam(e) {
  var t = e.target.closest('[data-dchuy],[data-dchen]');
  if (!t) return null;
  e.stopPropagation();
  return t.hasAttribute('data-dchuy') ? dcHuy(t.getAttribute('data-dchuy')) : dcHen(t.getAttribute('data-dchen'));
}

/* v1053: link tin Zalo "Nhà cung cấp giao dư" mở thẳng đơn (/don-mua-hang?mo=<mã>), một lần lúc nạp trang. */
var PO_MO = null;
try { PO_MO = vgbMoTuDiaChi(location.search, location.pathname, '/don-mua-hang'); } catch (ePoMo) { PO_MO = null; }

/* v1053 (anh Việt chọn 25/12/2026): phần nhà cung cấp giao dư, máy đã soạn đơn và phiếu nhập, Thu mua bấm một nút. */
var GDU_LY_DO = ['Không đặt, không dùng tới', 'Nhà cung cấp giao nhầm', 'Gần hết hạn hoặc hư'];
/* v1308: ảnh phiếu giao Kho chụp lúc nhận, chạm vào thì xem to trong app (rndXemAnh). */
function pgAnhNhan(ds) {
  if (!(ds || []).length) return '';
  return '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">' + ds.map(function (u) {
    return /\.pdf$/i.test(u) ? '<a href="' + h(u) + '" target="_blank" style="display:inline-flex;align-items:center;min-height:44px;font-size:13px">Xem phiếu giao (PDF)</a>'
      : '<button type="button" data-pganh="' + h(u) + '" aria-label="Xem ảnh phiếu giao" style="padding:0;border:0;background:none;cursor:pointer"><img src="' + h(u) + '" alt="Ảnh lúc nhận hàng" style="display:block;width:88px;height:88px;object-fit:cover;border-radius:10px;border:1px solid #e5e7eb"></button>';
  }).join('') + '</div>';
}
function gduKhoi(d) {
  var g = d.giao_du;
  if (!g) return '';
  var mau = g.cho ? 'background:#fffbeb;border:1.5px solid #fcd34d' : 'background:#f7f8fa;border:1.5px solid #e5e7eb';
  var html = '<div class="card" style="padding:13px 14px;' + mau + '">' +
    '<div style="font-size:15px;font-weight:700;color:' + (g.cho ? '#7c4a03' : '#374151') + '">' +
    (g.cho ? 'Nhà cung cấp giao dư, chờ duyệt' : g.tra ? 'Phần giao dư đã trả nhà cung cấp' : 'Phần giao dư đã nhập kho') + '</div>' +
    '<div style="font-size:13px;color:#5a6070;line-height:1.55;margin-top:4px">Giao cùng phiếu nhập ' + h(g.tu_phieu) + (g.ngay ? ' ngày ' + ngayNgan(g.ngay) : '') +
    ' của đơn ' + h(g.tu_don) + '. ' + (g.cho ? 'Kho đang để riêng, chưa vào sổ kho. Giá máy lấy theo đơn gốc.' : '') + '</div>';
  if (g.cho) {
    html += '<div style="margin-top:8px">' + (d.mon || []).map(function (m) {
      return '<div style="display:flex;align-items:center;gap:10px;padding:6px 0"><span style="flex:none">' + anhMon((g.anh_mon || {})[m.ma]) + '</span>' +
        '<span style="flex:1;min-width:0;font-size:14px;word-break:break-word">' + h(m.ten || m.ma) + '</span>' +
        '<b style="white-space:nowrap;font-size:15px">dư ' + num(m.sl) + ' ' + h(m.dvt || '') + '</b></div>';
    }).join('') + '</div>';
  }
  if ((g.anh || []).length) {
    html += pgAnhNhan(g.anh);
  }
  if (g.cho && g.duyet_duoc) {
    html += '<button type="button" class="btn" data-gduok="' + h(d.name) + '" style="margin:10px 0 0;width:100%">Nhập kho phần dư</button>' +
      '<button type="button" class="btn gh" data-gdutra="' + h(d.name) + '" style="margin:8px 0 0;width:100%;color:#b3261e;border-color:#fecdca">Trả nhà cung cấp</button>';
  } else if (g.cho) {
    html += '<div style="font-size:13px;color:#7c4a03;margin-top:8px">Chờ Thu mua duyệt.</div>';
  }
  return html + '</div>';
}
function gduHoiLyDo() {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:8px">Vì sao trả lại phần giao dư?</div>' +
      '<div style="font-size:15px;color:var(--ui-text-2,#5a6070);line-height:1.5;margin-bottom:12px">Kho nhận tin kèm lý do này và để riêng hàng chờ nhà cung cấp lấy về.</div>' +
      GDU_LY_DO.map(function (t, i) { return '<button type="button" class="btn gh" data-ly="' + i + '" style="margin-top:8px">' + h(t) + '</button>'; }).join('') +
      '<button type="button" class="btn gh" data-ly="khac" style="margin-top:8px">Lý do khác</button>' +
      '<button type="button" class="btn" data-n style="margin-top:8px">Quay lại</button></div>';
    document.body.appendChild(ov);
    ov.onclick = async function (e) {
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); return res(null); }
      var k = e.target.getAttribute('data-ly');
      if (k == null) return;
      ov.remove();
      res(k === 'khac' ? await promptSheet('Lý do trả phần giao dư', 'Ghi ngắn cho Kho và nhà cung cấp biết') : GDU_LY_DO[+k]);
    };
  });
}
async function gduBam(e) {
  var t = e.target.closest('[data-gduok],[data-gdutra]');
  if (!t) return null;
  var don = t.getAttribute('data-gduok') || t.getAttribute('data-gdutra'), ly = '';
  if (t.hasAttribute('data-gdutra')) {
    ly = await gduHoiLyDo();
    if (ly === null) return false;
    if (!String(ly).trim()) { toast('Ghi lý do để Kho và nhà cung cấp biết.', 4000); return false; }
  } else if (!await confirmSheet('Nhập kho phần giao dư?', 'Hàng vào kho theo giá đơn gốc, tính vào công nợ nhà cung cấp khi hoá đơn về.', 'Nhập kho')) return false;
  else { ly = await ndtHoi({ don: don }); if (ly === null) return false; }
  busy(1);
  try {
    var r = t.hasAttribute('data-gdutra') ? await api('vagabond.nhan_du.tra_ncc', { don: don, ly_do: ly }) : await api('vagabond.nhan_du.duyet', { don: don, ly_do_vuot: ly });
    toast(r.phieu ? '✓ Đã nhập kho phần dư, phiếu ' + r.phieu : 'Đã báo Kho trả phần dư', 5000);
    return true;
  } catch (e2) { toast(errMsg(e2), 7000); return false; }
  finally { busy(0); }
}

/* v1060 (anh Việt chọn 25/12/2026): nhà cung cấp trả lời đơn trên Cổng nhà cung cấp. Đơn chỉ đổi ngày khi Thu mua bấm Đồng ý. */
var NTL_MAU = { 'Chờ Thu mua': ['#fffbeb', '#fcd34d', '#7c4a03'], 'Không đồng ý': ['#f7f8fa', '#e5e7eb', '#374151'] };
/* Chữ nhà cung cấp gõ dài tới 500 ký tự và danh sách món không biết trước độ dài: để dưới hàng nút, dài thì bấm mới mở (luật màn 17). */
function ntlDai(nhan, dong) {
  dong = dong.filter(Boolean);
  if (!dong.length) return '';
  var than = dong.map(function (x) { return '<div style="white-space:pre-line;overflow-wrap:anywhere;margin-top:4px">' + h(x) + '</div>'; }).join('');
  if (dong.join(' ').length <= 80 && dong.join('').indexOf('\n') < 0) return '<div style="font-size:14px;line-height:1.55">' + than + '</div>';
  return '<details style="font-size:14px;line-height:1.55"><summary style="min-height:44px;line-height:44px;cursor:pointer;font-weight:700;color:#0B7C93">' + nhan + '</summary>' + than + '</details>';
}
/* Một câu ngắn cho đầu khối và hộp hỏi lại: nhiều món thì đếm số. */
function ntlGon(r) { return r.loai === 'Thiếu món' && (r.mon || []).length > 1 ? 'Thiếu ' + r.mon.length + ' món' : r.cau; }
function ntlKhoi(d) {
  var r = d.ncc_tra_loi, n = d.ncc_nghi, html = '';
  if (r) {
    var mau = NTL_MAU[r.trang_thai] || ['#f0fdf4', '#bbf7d0', '#166534'], cho = r.trang_thai === 'Chờ Thu mua';
    html += '<div class="card" style="padding:13px 14px;background:' + mau[0] + ';border:1.5px solid ' + mau[1] + '"><div style="font-size:15px;font-weight:700;color:' + mau[2] + '">' +
      (cho ? (r.loai === 'Thiếu món' ? 'Nhà cung cấp báo thiếu món, chờ trả lời' : 'Nhà cung cấp xin đổi ngày giao, chờ trả lời') : r.loai === 'Nhận đơn' ? 'Nhà cung cấp đã nhận đơn' : r.trang_thai + ' với nhà cung cấp') + '</div>' +
      (r.loai === 'Nhận đơn' ? '' : '<div style="font-size:14px;line-height:1.55;margin-top:4px;overflow-wrap:anywhere;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden">' + h(ntlGon(r)) + '</div>') +
      '<div style="font-size:13px;color:#5a6070;margin-top:4px">' + h(r.ten_nguoi) + ' · ' + h(dcLuc(r.luc)) + '</div>' +
      (cho ? '<div style="display:flex;gap:8px;margin-top:10px"><button type="button" class="btn gh" data-ntlkhong="' + h(r.ma) + '" style="flex:1;margin:0;min-height:44px;padding:12px 8px;font-size:16px">Không đồng ý</button>' +
        '<button type="button" class="btn" data-ntlok="' + h(r.ma) + '" style="flex:1;margin:0;min-height:44px;padding:12px 8px;font-size:16px">Đồng ý</button></div><div style="font-size:13px;color:#5a6070;margin-top:6px">' +
        (r.loai === 'Thiếu món' ? 'Đồng ý thì nhà cung cấp giao phần còn lại. Không chờ phần thiếu nữa thì bấm thêm Huỷ phần chưa giao.' : 'Đồng ý thì đơn hẹn lại đúng ngày này.') + ' Nhà cung cấp nhận email kết quả.</div>' : '') +
      ntlDai(ntlGon(r) !== r.cau ? 'Xem ' + r.mon.length + ' món thiếu' + (r.ghi_chu ? ' và ghi chú' : '') : 'Xem ghi chú', (ntlGon(r) !== r.cau ? r.cau.split('; ') : []).concat(r.ghi_chu ? ['Ghi chú: ' + r.ghi_chu] : [])) +
      ntlDai('Xem câu đã trả lời', r.phan_hoi ? ['Đã trả lời: ' + r.phan_hoi] : []) + '</div>';
  }
  if (n) html += '<div class="card" style="padding:12px 14px;font-size:14px;line-height:1.55"><b>Nhà cung cấp nghỉ ' + ngayNgan(n.tu) + ' đến hết ' + ngayNgan(n.den) + '</b>' + (n.chot ? '<div>Nhận đơn đến hết ' + ngayNgan(n.chot) + '</div>' : '') + ntlDai('Xem ghi chú', n.ghi ? [n.ghi] : []) + '</div>';
  return html;
}
async function ntlBam(e, d) {
  var t = e.target.closest('[data-ntlok],[data-ntlkhong]');
  if (!t) return null;
  var ok = t.hasAttribute('data-ntlok'), r = d.ncc_tra_loi, ly = '';
  if (ok) { if (!await confirmSheet('Đồng ý với nhà cung cấp?', ntlGon(r) + '. Nhà cung cấp nhận email ngay.', 'Đồng ý')) return false; }
  else {
    ly = await promptSheet('Vì sao không đồng ý?', 'Nhà cung cấp đọc câu này trong email. Ví dụ: vẫn cần đúng ngày đã hẹn.');
    if (ly === null) return false;
    if (!String(ly).trim()) { toast('Ghi lý do để nhà cung cấp biết phải làm gì.', 4000); return false; }
  }
  busy(1);
  try { await api('vagabond.ncc_tra_loi.xu', { ma: r.ma, dong_y: ok ? 1 : 0, phan_hoi: String(ly).trim() }); toast('Đã trả lời nhà cung cấp.', 4000); return true; }
  catch (e2) { toast(errMsg(e2), 7000); return true; }
  finally { busy(0); }
}

async function scrDonMua() {
  if (PO_MO) { poXem = PO_MO; PO_MO = null; return go(scrDonMuaXem); }
  frame('Đơn mua hàng', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn mua hàng...</div></div>');
  var kq;
  try { kq = await api('vagabond.mua_hang.ds_po', { so_ngay: poNgay, tu_khoa: poTim, nhom: poNhom }); }
  catch (e) {
    frame('Đơn mua hàng', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  /* Loc theo chip lam o MAY CHU roi, o day chi ve ra. */
  var ds = kq.don || [];

  var html = '<input type="file" id="bgmTep" multiple accept="image/*,application/pdf" style="display:none">' +
    '<button type="button" data-bgmmo style="display:flex;gap:14px;align-items:center;width:100%;min-height:84px;padding:14px 16px;border:0;border-radius:22px;background:linear-gradient(135deg,#2a2c6b,#3c7fa8);color:#fff;text-align:left;font:inherit;margin-bottom:14px;cursor:pointer">' +
    '<span style="flex:none;width:52px;height:52px;border-radius:16px;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;font-size:26px">📄</span>' +
    '<span style="flex:1;min-width:0"><b style="font-size:17px;display:block">Soạn đơn từ báo giá</b><span style="font-size:14px;line-height:1.45;display:block;margin-top:2px">Chọn tệp PDF hoặc chụp ảnh báo giá. Hệ thống soạn sẵn đơn mua để bạn kiểm.</span></span></button>';

  html += '<div id="ztmKhoi">' + ztmKhoi() + '</div>';
  html += '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#5a6070">ĐƠN MUA HÀNG ' + (poNgay ? h(poNgay) + ' NGÀY GẦN ĐÂY' : 'TẤT CẢ') + '</div>' +
    '<div style="font-size:24px;font-weight:800">' + money(kq.tong_tien) + ' đ</div>' +
    '<div style="font-size:12.5px;color:#6b7280">' + money(kq.tong_dong) + ' đơn · đang xem ' + money(ds.length) + '</div>' +
    mkNhacCat(kq.bi_cat, 'đơn') + '</div>';

  html += locGonThe([{ ten: 'Trạng thái', tap: poNhom, html: mkChipNhom(kq.nhom, kq.dem, poNhom, 'data-ponhom') },
    { ten: 'Mọi ngày', ngay: 1, html: mkChipNgay([[30, '30 ngày'], [60, '60 ngày'], [180, '6 tháng'], [0, 'Tất cả']], poNgay, 'data-pongay') }]);
  html += mkOTim('poTim', poTim, 'Tìm theo mã đơn hoặc tên nhà cung cấp...');

  if (!ds.length) {
    html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div><div>Không có đơn nào ở nhóm này.</div></div></div>';
  } else {
    html += '<div class="lst">' + ds.map(function (d) {
      var mau = { tre_hen: '#b3261e', cho_hoa_don: '#b45309', nhap: '#6b7280', xong: '#0f766e' }[d.nhom] || '#374151';
      var ten = '';
      (kq.nhom || []).forEach(function (n) { if (n.k === d.nhom) ten = n.ic + ' ' + n.ten; });
      return '<div class="shi" data-po="' + h(d.name) + '" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="flex:1;min-width:0">' +
        '<b style="font-size:14.5px">' + h(d.supplier_name || d.supplier) + '</b>' +
        '<div style="font-size:12px;color:#5a6070">' + h(d.name) + ' · đặt ' + ngayNgan(d.ngay) +
        (d.hen ? ' · hẹn ' + (d.hen_lai ? 'lại ' : '') + ngayNgan(d.hen) : '') + '</div>' +
        ((d.kho || []).length ? '<div style="font-size:13px;color:#374151;margin-top:3px">Giao về <b>' + h(pvRutGon(d.kho, 2, 'kho')) + '</b></div>' : '') +
        '<div style="font-size:12px;color:' + mau + ';font-weight:600;margin-top:3px">' + h(ten) +
        (d.tre_ngay ? ' ' + d.tre_ngay + ' ngày' : '') +
        (d.nhom === 'nhan_mot_phan' ? ' · đã nhận ' + Math.round(d.per_received) + '%' : '') +
        (d.con_nhan > 0.0001 ? ' · <span style="color:#b45309">còn ' + money(d.con_nhan) + ' của ' + d.so_mon_con + ' món</span>' : '') + '</div>' +
        (d.giao_du && d.nhom === 'nhap' ? '<div style="margin-top:5px"><span style="display:inline-block;background:#fef3c7;color:#92400e;border-radius:9px;padding:3px 9px;font-size:13px;font-weight:700">Giao dư, chờ duyệt</span></div>' : '') +
        (d.ncc_cho ? '<div style="margin-top:5px"><span style="display:inline-block;background:#fef3c7;color:#92400e;border-radius:9px;padding:3px 9px;font-size:13px;font-weight:700">Cần trả lời nhà cung cấp</span></div>' : '') +
        (d.trang_thai_gui_email ? '<div style="margin-top:5px">' + thuChip(d.trang_thai_gui_email) + '</div>' : '') +
        '</div>' +
        '<b style="white-space:nowrap">' + money(d.grand_total) + ' đ</b></div>';
    }).join('') + '</div>';
  }

  var b = frame('Đơn mua hàng', html);
  b.onclick = function (e) {
    if (e.target.closest('[data-bgmmo]')) { var tep = document.getElementById('bgmTep'); tep.value = ''; return tep.click(); }
    if (ztmBam(e.target)) return;
    var t = e.target.closest('[data-ponhom]');
    if (t) { poNhom = t.getAttribute('data-ponhom'); return go(scrDonMua, true); }
    t = e.target.closest('[data-pongay]');
    if (t) { poNgay = parseInt(t.getAttribute('data-pongay'), 10); return go(scrDonMua, true); }
    t = e.target.closest('[data-po]');
    if (t) { poXem = t.getAttribute('data-po'); return go(scrDonMuaXem, true); }
  };
  var o = document.getElementById('poTim');
  if (o) o.onchange = function () { poTim = o.value; go(scrDonMua, true); };
  document.getElementById('bgmTep').onchange = function () { bgmChonTep(this.files); };
  ztmTai();
}

/* ---------------- Tin Zalo nhà cung cấp (v1338) ----------------
   Khối đầu màn Đơn mua hàng, không phải màn mới. Anh Việt chọn 01/01/2027: nối qua Pancake, gửi từ Zalo Thu mua đang dùng.
   Hệ thống đọc chat đã chọn rồi soạn sẵn; tin nào đi ra cũng do người bấm. Chỉ tài khoản dùng số Zalo đó thấy tin.
   Máy chủ: vagabond.zalo_tm. */
var ZTM = null, ztmLoc = '', ztmHet = 0;
var ZTM_LOAI = { giao: ['Giao hàng', 'b'], nhan: ['Đã nhận đơn', 'g'], thieu: ['Thiếu hàng', 'r'], tien: ['Thanh toán', 'y'], gia: ['Báo giá', 'y'], nguon: ['Nguồn mới', 'b'], khac: ['Chờ trả lời', 'y'] };
var ZTM_NHOM = [['giao', 'Giao hàng', ['giao', 'nhan', 'thieu']], ['tien', 'Thanh toán', ['tien']], ['gia', 'Báo giá', ['gia']], ['nguon', 'Nguồn mới', ['nguon']], ['khac', 'Việc khác', ['khac']]];
var ZTM_BUOC = [['Chờ báo giá', 'Đã hỏi, chờ họ gửi giá'], ['Chờ mẫu', 'Họ hẹn gửi mẫu thử'], ['Đang thử', 'Mẫu đã về, Bếp hoặc R&D đang thử'], ['Đã chốt', 'Nhận làm nhà cung cấp, việc này xong'], ['Bỏ', 'Không dùng nguồn này']];
var ZTM_GUI = { 'Đang gửi': ['Đang gửi', 'b'], 'Chưa rõ': ['Kiểm trên Zalo', 'r'], 'Đã gửi': ['Đã trả lời', 'g'] };
var ZTM_NUT = 'width:auto;margin:0;min-height:44px;padding:0 14px;font-size:15px;flex:1;display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;text-decoration:none';
var ZTM_O = 'width:100%;box-sizing:border-box;min-height:46px;font-size:16px;font-weight:400;text-align:left;padding:0 12px;border:1px solid #d0d5dd;border-radius:12px;background:#fff';
async function ztmTai() {
  var con = vgbManNay();
  try { ZTM = await api('vagabond.zalo_tm.cho_man', {}); } catch (e) { ZTM = { loi: errMsg(e) }; }
  if (con()) ztmVe();
}
function ztmVe() { var o = document.getElementById('ztmKhoi'); if (o) o.innerHTML = ztmKhoi(); }
function ztmHop(k) { return ((ZTM_NHOM.filter(function (n) { return n[0] === k; })[0] || [])[2]) || []; }
function ztmDau(phu, nut) {
  return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1;min-width:0"><b style="font-size:17px;display:block">Tin Zalo nhà cung cấp</b><div style="font-size:13px;line-height:1.45;color:#475467;margin-top:2px;overflow-wrap:anywhere">' + phu + '</div></div>' + (nut || '') + '</div>';
}
function ztmNut(khoa, chu, phu) { return '<button type="button" class="btn' + (phu ? ' gh' : '') + '" data-ztm="' + khoa + '" style="' + ZTM_NUT + '">' + chu + '</button>'; }
function ztmThe(t) { return '<div class="card" style="padding:14px">' + t + '</div>'; }
/* Ngày nào sớm nhất, việc gì, của ai: nhìn một dòng là biết có phải mở không. */
function ztmDong(x) {
  var l = ZTM_LOAI[x.loai] || ZTM_LOAI.khac, g = ZTM_GUI[x.gui];
  return '<div role="button" tabindex="0" data-phim="1" data-ztmx="' + h(x.ma) + '" style="padding:12px 0;border-top:1px solid #f0f2f6;cursor:pointer;min-height:44px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><b style="flex:1;min-width:0;font-size:15px;overflow-wrap:anywhere">' + h(x.ten) + '</b><span style="font-size:13px;color:#667085;white-space:nowrap">' + h(ztmLuc(x.luc)) + '</span></div>' +
    '<div style="font-size:14px;line-height:1.45;color:#344054;margin:3px 0 7px;overflow-wrap:anywhere">' + h(x.tom_tat) + '</div>' +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + ccChip(l[0], l[1]) + (x.loai === 'nguon' && x.tt !== 'Mới' ? ccChip(x.tt, 'y') : '') + (+x.den_hen ? ccChip('Tới ngày nhắc', 'r') : x.nhac ? ccChip('Nhắc ' + ngayNgan(x.nhac).slice(0, 5), 'x') : '') +
    (+x.moi ? ccChip('Bên mới', 'x') : '') + (g ? ccChip(g[0], g[1]) : '') + '</div></div>';
}
function ztmLuc(s) { s = String(s || ''); return s.slice(0, 10) === today() ? s.slice(11, 16) : ngayNgan(s.slice(0, 10)).slice(0, 5); }
/* Rỗng: người này không dùng phần Zalo, màn Đơn mua hàng y như cũ. */
function ztmKhoi() {
  var z = ZTM, tt = (z || {}).tt || {};
  if (!z) return '';
  if (z.loi) return ztmThe(ztmDau(h(z.loi)) + '<div style="display:flex;margin-top:10px">' + ztmNut('tai', 'Tải lại', 1) + '</div>');
  if (z.khai) return ztmThe(ztmDau('Nối Zalo Thu mua để hệ thống đọc tin giao hàng, thanh toán, báo giá rồi soạn sẵn việc và câu trả lời.') + '<div style="display:flex;margin-top:10px">' + ztmNut('cai', 'Nối Zalo') + '</div>');
  var hong = +z.bat && tt.luc && !+tt.ok ? tt.chu : '';
  if (z.gd) return ztmThe(ztmDau(hong ? '<span style="color:#b42318">' + h(hong) + '</span>' : !+z.bat ? (z.trang ? 'Đang tắt.' : 'Chưa nối Zalo Thu mua.') : 'Đang chạy. Nội dung chat chỉ tài khoản dùng số Zalo này xem được.') + '<div style="display:flex;margin-top:10px">' + ztmNut('cai', z.trang ? 'Cài đặt' : 'Nối Zalo', 1) + '</div>');
  var nut = '<button type="button" class="btn gh" data-ztm="cai" style="' + ZTM_NUT + ';width:auto;flex:none">Cài đặt</button>';
  if (!+z.bat) return ztmThe(ztmDau('Đang tắt, hệ thống không đọc tin Zalo.', nut));
  if (!+z.so_chat) return ztmThe(ztmDau(hong ? '<span style="color:#b42318">' + h(hong) + '</span>' : 'Đã nối. Chọn nhóm và người cần đọc thì hệ thống mới bắt đầu.', nut) + '<div style="display:flex;margin-top:10px">' + ztmNut('chat', 'Chọn chat nhà cung cấp') + '</div>');
  var tat = z.ds || [], dem = {}, ds;
  ZTM_NHOM.forEach(function (n) { dem[n[0]] = tat.filter(function (x) { return n[2].indexOf(x.loai) >= 0; }).length; });
  ds = tat.filter(function (x) { return locQua(ztmLoc, function (k) { return ztmHop(k).indexOf(x.loai) >= 0; }); });
  if (ztmLoc && !ds.length) { ztmLoc = ''; ds = tat; }
  var chip = tat.length > 3 ? '<div style="margin-top:10px">' + locGon([{ ten: 'Loại việc', tap: ztmLoc, html: kmHangChip([['', 'Tất cả loại việc', tat.length]].concat(ZTM_NHOM.filter(function (n) { return dem[n[0]]; }).map(function (n) { return [n[0], n[1], dem[n[0]]]; }))
    .map(function (n) { return posChipNut('data-ztmloc="' + n[0] + '"', n[1] + ' <b>' + n[2] + '</b>', ztmLoc === n[0]); }).join('')) }], { bo: 'ztmbo' }) + '</div>' : '';
  return ztmThe(ztmDau((hong ? '<span style="color:#b42318">' + h(hong) + '</span>' : 'Đang đọc ' + money(z.so_chat) + ' chat' + (tt.luc ? ', lần cuối ' + h(ztmLuc(tt.luc)) : '') + '. ' + (tat.length ? '<b>' + money(tat.length) + ' việc</b> chờ xử lý' : 'Không có việc nào chờ')), nut) +
    '<div style="display:flex;gap:8px;margin-top:12px">' + ztmNut('gui', 'Gửi đơn, uỷ nhiệm chi') + '</div>' + chip +
    (ds.length ? '<div style="margin-top:10px">' + ds.slice(0, ztmHet ? ds.length : 4).map(ztmDong).join('') + '</div>' : '') +
    (ds.length > 4 && !ztmHet ? '<div style="display:flex;margin-top:4px">' + ztmNut('het', 'Xem thêm ' + (ds.length - 4) + ' việc', 1) + '</div>' : ''));
}
/* Trả true khi cú bấm thuộc khối này. */
function ztmBam(t) {
  var n;
  if (!t.closest('#ztmKhoi')) return false;
  if ((n = t.closest('[data-ztmloc]'))) { ztmLoc = n.getAttribute('data-ztmloc'); ztmVe(); return true; }
  if (t.closest('[data-ztmbo]')) { ztmLoc = ''; ztmVe(); return true; }
  if ((n = t.closest('[data-ztmx]'))) { ztmXem(n.getAttribute('data-ztmx')); return true; }
  if ((n = t.closest('[data-ztm]'))) {
    n = n.getAttribute('data-ztm');
    if (n === 'tai') ztmTai(); else if (n === 'cai') ztmCai(); else if (n === 'chat') ztmChat(); else if (n === 'gui') ztmDsGui(); else if (n === 'het') { ztmHet = 1; ztmVe(); }
    return true;
  }
  return false;
}
async function ztmGoi(ham, dl) {
  busy(1);
  try { return await api('vagabond.zalo_tm.' + ham, dl || {}); } catch (e) { toast(errMsg(e), 7000); return null; } finally { busy(0); }
}
/* Một tấm, nội dung vẽ lại trong thân; bấm liền hai lần chỉ chạy một lần. */
function ztmTam(tua, bam) {
  var k = hopKhung(tua, '<div data-ztmthan></div>', ''), ban = 0;
  k.than = k.box.querySelector('[data-ztmthan]');
  k.ov.onclick = function (e) { if (e.target === k.ov && !ban) k.dong(); };
  k.box.onclick = async function (e) {
    if (ban) return;
    if (e.target.closest('.x')) return k.dong();
    ban = 1;
    try { await bam(e.target); } finally { ban = 0; }
  };
  return k;
}
function ztmMuc(tua, than) { return '<div style="margin-top:16px"><div style="font-size:15px;font-weight:700;margin-bottom:6px">' + tua + '</div>' + than + '</div>'; }
function ztmHang(t) { return '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + t + '</div>'; }
/* Dòng chọn một trong nhiều (đơn mua, hoá đơn): cả dòng là nút, dòng đang chọn có viền và dấu. */
function ztmChonDong(khoa, gt, on, tren, duoi, phai) {
  return '<button type="button" aria-pressed="' + (on ? 'true' : 'false') + '" data-' + khoa + '="' + h(gt) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;min-height:52px;padding:8px 12px;margin-bottom:8px;border-radius:12px;border:' + (on ? '2px solid #0f766e;background:#f0fdfa' : '1px solid #d0d5dd;background:#fff') + ';font:inherit;color:#101828;text-align:left;cursor:pointer">' +
    '<span style="flex:1;min-width:0"><b style="font-size:15px;display:block;overflow-wrap:anywhere">' + tren + '</b><span style="font-size:13px;color:#475467">' + duoi + '</span></span>' + (phai || '') + (on ? '<span aria-hidden="true" style="color:#0f766e;font-weight:700">✓</span>' : '') + '</button>';
}
function ztmSo(x) { return Number(x).toLocaleString('vi-VN', { maximumFractionDigits: 2 }); }
function ztmTien(x, te) { return te && te !== 'VND' ? ztmSo(x) + ' ' + te : money(x) + ' đ'; }

/* Đổi đơn, đổi ngày thì câu soạn sẵn đổi theo: câu cũ còn lại là báo sai cho nhà cung cấp. */
function ztmDoiCau(r) {
  if (!r.mau) return;
  r.cau = r.mau[r.ngay ? 1 : 0].replace(' đơn @don', r.chon ? ' đơn ' + r.chon : ' đơn hàng').replace('@ngay', ngayNgan(r.ngay).slice(0, 5));
}
async function ztmXem(ma) {
  var r = await ztmGoi('xem', { ma: ma }), sua = 0, het = 0, kem = 1;
  if (!r) return ztmTai();
  function cau() { var o = k.than.querySelector('#ztmCau'); return o ? o.value : r.cau; }
  function ve(moi) {
    var c = sua && !moi ? cau() : r.cau;
    if (moi) sua = 0;
    k.than.innerHTML = ztmXemHtml(r, c, het, kem);
  }
  function xong(x) { if (!x) return 0; ZTM = x.man; ztmVe(); toast(x.bao, 4000); return 1; }
  function hd() { return (r.hd || []).filter(function (x) { return x.ma === r.chon; })[0]; }
  var k = ztmTam(r.ten, async function (t) {
    var n = function (a) { return t.closest('[data-' + a + ']'); }, v = function (e, a) { return e.getAttribute('data-' + a); }, e, x;
    if ((e = n('ztmdon'))) { r.chon = v(e, 'ztmdon'); ztmDoiCau(r); return ve(1); }
    if ((e = n('ztmhd'))) { r.chon = v(e, 'ztmhd'); kem = 1; r.cau = hd().cau; return ve(1); }
    if (n('ztmhet')) { het = 1; return ve(); }
    if (n('ztmkem')) { kem = n('ztmkem').checked ? 1 : 0; return; }
    if (n('ztmngay')) { x = await hoiNgay(r.ngay || today(), 'Nhà cung cấp giao ngày nào?'); if (x) { r.ngay = x; ztmDoiCau(r); ve(1); } return; }
    if ((e = n('ztmlam'))) {
      x = v(e, 'ztmlam');
      if ((x === 'hen' || x === 'vet') && !r.chon) return toast('Chọn đơn mua trước.', 3000);
      if (x === 'hen' && !r.ngay) return toast('Chọn ngày giao trước.', 3000);
      if (xong(await ztmGoi('lam', { ma: ma, viec: x, don: r.chon || '', ngay: x === 'hen' ? r.ngay : '' }))) k.dong();
      return;
    }
    if (n('ztmbuoc')) {
      x = await hoiChon('Nguồn này tới bước nào?', '', ZTM_BUOC.map(function (b) { return { k: b[0], nhan: b[0], mo_ta: b[1] }; }), r.tt, 1);
      if (!x) return;
      e = x === 'Đã chốt' || x === 'Bỏ' ? '' : await hoiNgay(addDays(today(), 3), 'Nhắc lại ngày nào?');
      if (e === null) return;
      if (xong(await ztmGoi('lam', { ma: ma, viec: 'nguon', buoc: x, ngay: e }))) k.dong();
      return;
    }
    if (n('ztmncc')) { x = await gmChonNcc(); if (x && xong(await ztmGoi('lam', { ma: ma, viec: 'gan', ncc: x.ncc }))) { k.dong(); return ztmXem(ma); } return; }
    if (n('ztmnccmoi')) {
      k.dong();
      return nccTaoNhanh(r.ten_chat, async function (m) { if (m) xong(await ztmGoi('lam', { ma: ma, viec: 'gan', ncc: m })); back(); });
    }
    if ((e = n('ztmmon'))) { await ztmSuaMon(r, +v(e, 'ztmmon'), ma, function (m) { r.mon = m.mon; r.cau = m.cau; ve(1); }); return; }
    if (n('ztmluugia')) {
      x = await ztmGoi('luu_gia', { ma: ma, mon: JSON.stringify(r.mon) });
      if (x) { r.da_luu = x.ma; toast(+x.da_co ? 'Báo giá này đã lưu rồi' : 'Đã lưu báo giá nháp ' + x.so + ' món' + (+x.bo ? ', bỏ qua ' + x.bo + ' dòng thiếu mã hoặc giá' : ''), 5000); ve(); }
      return;
    }
    if (n('ztmchep')) return hsCopy(cau(), 'câu trả lời');
    if (n('ztmgui')) {
      if (!cau().trim()) return toast('Câu trả lời đang trống.', 3000);
      x = await ztmGoi('gui', { ma: ma, chu: cau(), hd: r.loai === 'tien' && kem && hd() && hd().unc ? r.chon : '' });
      if (!x) return;
      r.gui = x.tt === 'Mới' ? '' : x.tt;
      toast(x.bao || 'Đã gửi qua Zalo', x.bao ? 7000 : 3000);
      sua = 1; ve(); ztmTai();
    }
  });
  k.than.oninput = function (e) { if (e.target.id === 'ztmCau') sua = 1; };
  ve();
}
function ztmXemHtml(r, cau, het, kem) {
  var l = ZTM_LOAI[r.loai] || ZTM_LOAI.khac, t = '', nut = 'style="' + ZTM_NUT + '"';
  t += '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;align-items:center">' + ccChip(l[0], l[1]) + (r.loai === 'nguon' ? ccChip(r.tt, 'y') : '') + '<span style="font-size:13px;color:#667085">' + h(ztmLuc(r.luc)) + (r.ten_chat && r.ten_chat !== r.ten ? ' · chat ' + h(r.ten_chat) : '') + '</span></div>' +
    '<div style="margin-top:10px;background:#f5f7fa;border-radius:14px;padding:10px 12px;font-size:15px;line-height:1.5">' + (r.tin || []).map(function (x) { return '<div style="margin:3px 0;overflow-wrap:anywhere;white-space:pre-line"><b>' + h(+x.ra ? 'Tiệm' : x.ai || r.ten_chat || 'Nhà cung cấp') + ':</b> ' + h(x.chu) + '</div>'; }).join('') + '</div>';
  if (!r.ncc) t += ztmMuc('Chưa gắn nhà cung cấp', '<div style="font-size:14px;line-height:1.5;color:#475467">Gắn rồi thì hệ thống mới tìm được đơn mua, hoá đơn và giá đang mua của bên này.</div>' + ztmHang('<button type="button" class="btn" data-ztmncc ' + nut + '>Chọn nhà cung cấp</button><button type="button" class="btn gh" data-ztmnccmoi ' + nut + '>Tạo mới</button>'));
  if (r.don && r.ncc) {
    var don = het ? r.don : r.don.filter(function (d, i) { return i < 4 || d.ma === r.chon; });
    t += ztmMuc('Đơn mua đang chờ giao', r.don.length ? don.map(function (d) { return ztmChonDong('ztmdon', d.ma, d.ma === r.chon, h(d.ma), (d.hen ? 'hẹn giao ' + ngayNgan(d.hen) : 'chưa có ngày hẹn') + (d.nhan > 0 ? ' · đã nhận ' + Math.round(d.nhan) + '%' : ''), '<b style="font-size:14px;white-space:nowrap">' + money(d.tien) + ' đ</b>'); }).join('') +
      (don.length < r.don.length ? ztmHang('<button type="button" class="btn gh" data-ztmhet ' + nut + '>Xem thêm ' + (r.don.length - don.length) + ' đơn</button>') : '') : '<div style="font-size:14px;color:#475467">Nhà cung cấp này không còn đơn nào chờ giao.</div>');
    if (r.don.length) t += r.loai === 'giao' ? '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;margin-top:4px"><div style="flex:1;font-size:15px">Ngày giao: <b>' + (r.ngay ? ngayNgan(r.ngay) : 'tin chưa nói rõ') + '</b></div><button type="button" class="btn gh" data-ztmngay style="' + ZTM_NUT + ';width:auto;flex:none">' + (r.ngay ? 'Đổi ngày' : 'Chọn ngày') + '</button></div>' +
      ztmHang('<button type="button" class="btn" data-ztmlam="hen" ' + nut + '>Ghi ngày giao vào đơn</button>') : ztmHang('<button type="button" class="btn" data-ztmlam="vet" ' + nut + '>Ghi chú vào đơn</button>');
  }
  if (r.hd && r.ncc) {
    var hds = het ? r.hd : r.hd.filter(function (d, i) { return i < 4 || d.ma === r.chon; }), dang = r.hd.filter(function (d) { return d.ma === r.chon; })[0];
    t += ztmMuc('Hoá đơn của nhà cung cấp này', (r.so_hd && !r.chon ? '<div style="font-size:14px;color:#93370d;margin-bottom:8px">Tin nhắc hoá đơn số ' + h(r.so_hd) + ' nhưng hệ thống chưa có số này, hoặc có nhiều tờ trùng số. Chọn tờ đúng.</div>' : '') + (r.hd.length ? hds.map(function (d) {
      var tra = (d.tra || [])[d.tra ? d.tra.length - 1 : 0];
      return ztmChonDong('ztmhd', d.ma, d.ma === r.chon, d.so ? 'Số ' + h(d.so) : 'Chưa ghi số hoá đơn', 'ngày ' + ngayNgan(d.ngay) + ' · ' + h(ztmTien(d.tong, d.te)) + (tra ? '<br>đã trả ' + ngayNgan(tra.ngay) : '') + (+d.unc ? ', có uỷ nhiệm chi' : ''), d.con > 0.5 ? ccChip(d.con < d.tong - 0.5 ? 'Còn một phần' : 'Chưa trả', 'y') : ccChip('Đã trả', 'g'));
    }).join('') + (hds.length < r.hd.length ? ztmHang('<button type="button" class="btn gh" data-ztmhet ' + nut + '>Xem thêm ' + (r.hd.length - hds.length) + ' hoá đơn</button>') : '') : '<div style="font-size:14px;color:#475467">Chưa có hoá đơn nào đã ghi sổ của nhà cung cấp này.</div>'));
    if (dang && +dang.unc) {
      for (var i = 0, mo = ''; i < dang.unc; i++) mo += '<a class="btn gh" target="_blank" rel="noopener" href="/api/method/vagabond.zalo_tm.tep_unc?ma=' + encodeURIComponent(r.ma) + '&hd=' + encodeURIComponent(dang.ma) + '&so=' + i + '" ' + nut + '>Mở uỷ nhiệm chi' + (dang.unc > 1 ? ' ' + (i + 1) : '') + '</a>';
      t += ztmHang(mo) + '<label style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;font-size:15px;margin-top:6px"><input type="checkbox" data-ztmkem' + (kem ? ' checked' : '') + ' style="width:20px;height:20px;margin:0;flex:none">Gửi kèm uỷ nhiệm chi</label>';
    }
  }
  if (r.mon) t += ztmMuc('Giá họ báo so với giá đang mua', (r.gom_thue === true ? '<div style="font-size:14px;color:#93370d;margin-bottom:6px">Tin ghi giá đã gồm thuế. Giá đang mua là giá chưa thuế, sửa lại giá trước khi so.</div>' : r.gom_thue == null && r.mon.length ? '<div style="font-size:14px;color:#475467;margin-bottom:6px">Tin chưa nói giá đã gồm thuế hay chưa. Giá đang mua là giá chưa thuế.</div>' : '') +
    (r.mon.length ? r.mon.map(ztmMonHtml).join('') : '<div style="font-size:14px;color:#475467">Chưa đọc được món nào có giá. Mở Zalo xem ảnh hoặc tệp báo giá, rồi dùng Soạn đơn từ báo giá.</div>') +
    (r.da_luu ? '<div style="font-size:14px;color:#067647;margin-top:8px">Đã lưu thành báo giá nháp ' + h(r.da_luu) + '.</div>' : r.mon.length && r.ncc ? ztmHang('<button type="button" class="btn" data-ztmluugia ' + nut + '>Lưu thành báo giá nháp</button>') : ''));
  if (r.loai === 'nguon') t += ztmMuc('Theo dõi nguồn này', (r.nhac ? '<div style="font-size:14px;color:#475467">Nhắc lại ngày ' + ngayNgan(r.nhac) + '.</div>' : '') + ztmHang('<button type="button" class="btn" data-ztmbuoc ' + nut + '>Đổi bước, hẹn ngày nhắc</button>'));
  if (r.ket_qua) t += '<div style="font-size:14px;color:#067647;margin-top:12px">' + h(r.ket_qua) + '</div>';
  var khoa = r.gui === 'Chưa rõ' || r.gui === 'Đang gửi';
  t += ztmMuc('Trả lời', (khoa ? '<div style="font-size:14px;color:#b42318;margin-bottom:8px">Chưa rõ câu này đã tới chưa. Mở Zalo kiểm lại rồi trả lời tiếp ở đó.</div>' : r.gui === 'Đã gửi' ? '<div style="font-size:14px;color:#067647;margin-bottom:8px">Đã gửi một câu qua Zalo.</div>' : '') +
    '<textarea id="ztmCau" rows="4" aria-label="Câu trả lời" placeholder="Gõ câu trả lời" style="' + ZTM_O + ';padding:10px 12px;line-height:1.5;min-height:110px;resize:vertical">' + h(cau) + '</textarea>' +
    ztmHang('<button type="button" class="btn gh" data-ztmchep ' + nut + '>Chép câu</button>' + (khoa ? '' : '<button type="button" class="btn" data-ztmgui ' + nut + '>Gửi qua Zalo</button>')));
  return t + '<div style="border-top:1px solid #eef1f5;margin-top:16px;padding-top:4px">' + ztmHang('<button type="button" class="btn gh" data-ztmlam="bo" ' + nut + '>Bỏ qua</button><button type="button" class="btn gh" data-ztmlam="xong" ' + nut + '>Đã xử lý xong</button>') + '</div>';
}
function ztmPt(x) { return ztmSo(Math.round(Math.abs(x) * 10) / 10) + '%'; }
function ztmMonHtml(m, i) {
  var s = m.ss, c = !m.ma ? ccChip('Chưa chọn mã', 'y') : m.gia == null ? ccChip('Chưa rõ giá', 'y') : !m.he_so ? ccChip('Sai đơn vị tính', 'r') : !s ? ccChip('Chưa từng mua', 'x') : s.pt >= 0.5 ? ccChip('Tăng ' + ztmPt(s.pt), 'r') : s.pt <= -0.5 ? ccChip('Giảm ' + ztmPt(s.pt), 'g') : ccChip('Bằng giá cũ', 'x');
  return '<div style="border-top:1px solid #f0f2f6;padding:10px 0"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><b style="flex:1;min-width:0;font-size:15px;overflow-wrap:anywhere">' + h(m.ten) + '</b>' + c + '</div>' +
    '<div style="font-size:14px;line-height:1.5;color:#344054;margin-top:3px">' + (m.gia == null ? 'Tin ghi: ' + h(m.gia_viet) : '<b>' + money(m.gia) + ' đ</b> mỗi ' + h(m.dvt || 'đơn vị')) + (+m.anh ? ' · đọc từ ảnh, kiểm lại' : '') +
    (s ? '<br>Đang mua ' + money(s.cu_kho * m.he_so) + ' đ mỗi ' + h(m.dvt) + (s.them_thang && Math.abs(s.pt) >= 0.5 ? '<br>' + (s.them_thang > 0 ? 'Tốn thêm' : 'Bớt được') + ' khoảng ' + money(Math.abs(s.them_thang)) + ' đ mỗi tháng' : '') : '') +
    (m.khac || []).map(function (k) { return '<br>' + h(k.ten) + ': ' + money(k.gia * (m.he_so || 1)) + ' đ, mua ngày ' + ngayNgan(k.ngay); }).join('') + '</div>' +
    '<div style="display:flex;margin-top:8px"><button type="button" class="btn gh" data-ztmmon="' + i + '" style="' + ZTM_NUT + ';width:auto;flex:none">' + (m.ma ? 'Sửa mã, đơn vị, giá' : 'Chọn mã hàng') + '</button></div></div>';
}
function ztmSuaMon(r, i, ma, ve) {
  var m = Object.assign({}, r.mon[i]);
  return new Promise(function (het) {
    function html() {
      return '<div style="font-size:14px;color:#475467;margin-bottom:10px">Tin ghi: ' + h(m.viet) + ' · ' + h(m.gia_viet) + '</div><div style="font-size:14px;font-weight:700;margin-bottom:6px">Mã hàng</div><button type="button" data-zsma style="' + ZTM_O + ';cursor:pointer">' + h(m.ma ? m.ten : 'Chọn mã hàng') + '</button>' +
        ((m.dvts || []).length ? '<div style="font-size:14px;font-weight:700;margin:12px 0 6px">Giá này tính cho</div>' + kmHangChip(m.dvts.map(function (u) { return posChipNut('data-zsdvt="' + h(u) + '"', h(u), u === m.dvt); }).join('')) : '') +
        '<label for="zsGia" style="display:block;font-size:14px;font-weight:700;margin:12px 0 6px">Giá chưa thuế</label><input id="zsGia" class="tin" type="text" data-oso="1" inputmode="decimal" autocomplete="off" value="' + (m.gia == null ? '' : m.gia) + '" style="' + ZTM_O + '">' + ztmHang('<button type="button" class="btn" data-zsluu style="' + ZTM_NUT + '">So lại giá</button>');
    }
    function gia() { var v = slDoc(k.than.querySelector('#zsGia').value); return v == null || isNaN(v) || v <= 0 ? null : v; }
    var k = ztmTam('Sửa món họ báo', async function (t) {
      var n, x;
      if ((n = t.closest('[data-zsdvt]'))) { m.gia = gia(); m.dvt = n.getAttribute('data-zsdvt'); k.than.innerHTML = html(); return; }
      if (t.closest('[data-zsma]')) {
        m.gia = gia();
        busy(1);
        try { x = await api('vagabond.bao_gia_mua.tim_mon', {}); } catch (e) { toast(errMsg(e), 6000); return; } finally { busy(0); }
        sheet('Chọn mã cho ' + m.viet, x.ds.map(function (y) { return { value: y.ma, label: y.ten, phu: y.dvt, tim: y.ma }; }), m.ma, async function (y) {
          busy(1);
          try { x = await api('vagabond.bao_gia_mua.mon_da_chon', { ma: y.value, dvt_viet: m.dvt || '' }); } catch (e) { return toast(errMsg(e), 6000); } finally { busy(0); }
          m.ma = y.value; m.ten = x.ten; m.dvt = x.dvt; m.dvts = x.dvts; k.than.innerHTML = html();
        }, 'tim');
        return;
      }
      if (!t.closest('[data-zsluu]')) return;
      m.gia = gia();
      x = await ztmGoi('so_gia', { ma: ma, mon: JSON.stringify(r.mon.map(function (y, j) { return j === i ? m : y; })) });
      if (x) { k.dong(); ve(x); }
    });
    var dong = k.dong; k.dong = function () { dong(); het(); };
    k.than.innerHTML = html();
  });
}

/* Chứng từ nên gửi: chọn sẵn hết, một lần bấm gửi lần lượt. Mỗi tờ đi đúng chat của nhà đó, hỏng tờ nào thì tờ đó ở lại. */
async function ztmDsGui() {
  var r = await ztmGoi('ds_gui');
  if (!r) return;
  var ds = r.ds, bo = {}, dang = 0, xong = 0, kt = {}, TEN = { don: 'Đơn đặt hàng', unc: 'Uỷ nhiệm chi', sao_ke: 'Đối chiếu công nợ' };
  function chon() { return ds.filter(function (x) { return !x.gui && !bo[x.k]; }); }
  function html() {
    if (!ds.length) return '<div style="font-size:15px;line-height:1.5;color:#475467;padding:8px 0">' + (xong ? 'Đã gửi ' + xong + ' chứng từ. ' : '') + 'Không còn chứng từ nào cần gửi. Hệ thống xem đơn mua đã xác nhận, uỷ nhiệm chi 14 ngày gần đây và đối chiếu công nợ đã lập, từ ngày chat được chọn.</div>';
    var n = chon().length;
    return '<div style="font-size:14px;line-height:1.5;color:#475467">Mỗi tờ gửi kèm tệp vào đúng chat của nhà cung cấp đó, từ Zalo Thu mua.</div>' +
      ztmHang('<button type="button" class="btn gh" data-zghet style="' + ZTM_NUT + '"' + (dang ? ' disabled' : '') + '>Chọn tất cả</button><button type="button" class="btn gh" data-zgbo style="' + ZTM_NUT + '"' + (dang ? ' disabled' : '') + '>Bỏ chọn tất cả</button>') +
      '<div style="margin-top:8px">' + ds.map(function (x) {
        var loi = kt[x.k] || (x.gui ? 'Chưa rõ tệp đã tới chưa. Mở Zalo kiểm lại.' : '');
        return '<div style="border-top:1px solid #f0f2f6;padding:10px 0"><label style="display:flex;flex-direction:row;gap:12px;align-items:flex-start;min-height:44px;cursor:pointer"><input type="checkbox" data-zgk="' + h(x.k) + '"' + (!x.gui && !bo[x.k] ? ' checked' : '') + (x.gui || dang ? ' disabled' : '') + ' style="width:22px;height:22px;margin:2px 0 0;flex:none">' +
          '<span style="flex:1;min-width:0"><b style="font-size:15px;display:block;overflow-wrap:anywhere">' + h(x.ten) + '</b><span style="display:block;font-size:14px;line-height:1.45;color:#344054;overflow-wrap:anywhere">' + h(x.chu) + (x.tien != null ? ' · ' + h(ztmTien(x.tien, x.te)) : '') + '</span><span style="display:block;font-size:13px;color:#667085">' + TEN[x.kieu] + ' · gửi vào ' + (+x.nhom ? 'nhóm ' : 'chat ') + h(x.ten_chat) + '</span></span></label>' +
          (loi ? '<div style="font-size:14px;color:#b42318;margin:6px 0 0 34px">' + h(loi) + '</div>' : '') + '<div style="display:flex;margin:6px 0 0 34px"><button type="button" class="btn gh" data-zgtay="' + h(x.k) + '" style="' + ZTM_NUT + ';width:auto;flex:none"' + (dang ? ' disabled' : '') + '>Đã gửi tay</button></div></div>';
      }).join('') + '</div>' + ztmHang('<button type="button" class="btn" data-zggui style="' + ZTM_NUT + ';min-height:50px"' + (dang || !n ? ' disabled' : '') + '>' + (dang ? 'Đang gửi ' + xong + '/' + dang : n ? 'Gửi ' + n + ' chứng từ qua Zalo' : 'Chưa chọn tờ nào') + '</button>');
  }
  function bo_(k) { ds = ds.filter(function (x) { return x.k !== k; }); }
  var k = ztmTam('Gửi cho nhà cung cấp', async function (t) {
    var n, x, i;
    if ((n = t.closest('[data-zgk]'))) { if (n.checked) delete bo[n.getAttribute('data-zgk')]; else bo[n.getAttribute('data-zgk')] = 1; k.than.innerHTML = html(); return; }
    if (t.closest('[data-zghet]')) { bo = {}; k.than.innerHTML = html(); return; }
    if (t.closest('[data-zgbo]')) { ds.forEach(function (y) { bo[y.k] = 1; }); k.than.innerHTML = html(); return; }
    if ((n = t.closest('[data-zgtay]'))) { n = n.getAttribute('data-zgtay'); if (await ztmGoi('gui_tep', { k: n, bo: 1 })) { bo_(n); k.than.innerHTML = html(); } return; }
    if (!t.closest('[data-zggui]')) return;
    var cho = chon();
    if (!cho.length) return;
    dang = cho.length; xong = 0;
    for (i = 0; i < cho.length; i++) {
      k.than.innerHTML = html();
      try { x = await api('vagabond.zalo_tm.gui_tep', { k: cho[i].k }); } catch (e) { x = { tt: '', bao: errMsg(e) }; }
      if (x.tt === 'Đã gửi') { xong++; if (x.bao) toast(x.bao, 6000); bo_(cho[i].k); }
      else if (x.tt === 'Bỏ') bo_(cho[i].k);
      else { kt[cho[i].k] = x.bao || 'Chưa gửi được. Thử lại.'; if (x.tt === 'Chưa rõ' || x.tt === 'Đang gửi') cho[i].gui = x.tt; }
    }
    n = dang; dang = 0; k.than.innerHTML = html();
    toast('Đã gửi ' + xong + '/' + n + ' chứng từ', 4000);
  });
  k.than.innerHTML = html();
}

/* Khai mã Pancake. Giám đốc khai thay được, chọn tài khoản sẽ dùng, và không thấy chat. */
function ztmCai() {
  var z = ZTM || {}, ai = z.chu || '', nhan = 'display:block;font-size:14px;font-weight:700;color:#344054;margin:14px 0 6px', phu = 'font-size:13px;line-height:1.45;color:#475467;margin-top:4px';
  function ten() { return ((z.nguoi || []).filter(function (x) { return x.k === ai; })[0] || {}).ten || 'Chọn tài khoản Thu mua'; }
  var k = ztmTam('Nối Zalo Thu mua qua Pancake', async function (t) {
    var n, m;
    if (t.closest('[data-zcai]')) { sheet('Tài khoản dùng số Zalo này', z.nguoi.map(function (x) { return { value: x.k, label: x.ten }; }), ai, function (x) { ai = x.value; k.than.querySelector('[data-zcai]').textContent = ten(); }, 'tim'); return; }
    if (t.closest('[data-zcchat]')) { k.dong(); return ztmChat(); }
    if (!(n = t.closest('[data-zcluu]'))) return;
    n = +n.getAttribute('data-zcluu');
    if (n && z.gd && !ai) return toast('Chọn tài khoản Thu mua sẽ dùng số Zalo này.', 4000);
    if (n && z.gd && z.chu && ai !== z.chu && !await confirmSheet('Đổi tài khoản dùng số Zalo?', 'Các chat đã chọn và việc đang chờ của tài khoản cũ sẽ bị xoá khỏi hệ thống. Tin trên Zalo không mất.', 'Đổi tài khoản', 1)) return;
    m = await ztmGoi('luu', n ? { trang: k.than.querySelector('#zcTrang').value, ma: k.than.querySelector('#zcMa').value, bat: 1, chu: ai } : { bat: 0, chu: ai });
    if (!m) return;
    ZTM = m; ztmVe();
    if (!n) { k.dong(); return toast('Đã tắt, hệ thống không đọc tin Zalo nữa', 4000); }
    m = await ztmGoi('thu');
    if (!m) return;
    k.dong(); toast('Đã nối. Một ngày qua có ' + m.so + (+m.du ? ' cuộc chat trở lên' : ' cuộc chat'), 5000);
    if (!ZTM.gd && !+ZTM.so_chat) ztmChat();
  });
  k.than.innerHTML = (z.gd ? '<div style="' + nhan + ';margin-top:0">Tài khoản dùng số Zalo này</div><button type="button" data-zcai style="' + ZTM_O + ';cursor:pointer">' + h(ten()) + '</button><div style="' + phu + '">Chỉ tài khoản này xem được tin và bấm gửi. Giám đốc không xem được chat.</div>' : '') +
    '<label for="zcTrang" style="' + nhan + '">Mã trang</label><input id="zcTrang" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="pzl_ và dãy số" value="' + h(z.trang || '') + '" style="' + ZTM_O + '"><div style="' + phu + '">Chép từ địa chỉ trang Zalo trên Pancake.</div>' +
    '<label for="zcMa" style="' + nhan + '">Mã truy cập trang</label><input id="zcMa" type="password" autocomplete="new-password" placeholder="' + (+z.co_ma ? 'Đã lưu, để trống là giữ nguyên' : 'Dán mã vào đây') + '" style="' + ZTM_O + '"><div style="' + phu + '">Pancake, Cài đặt trang, Công cụ, ô Public API access token. Lưu xong không ai xem lại được.</div>' +
    '<div style="font-size:13px;line-height:1.5;color:#93370d;background:#fffaeb;border-radius:12px;padding:8px 10px;margin-top:14px">Chỉ chat được chọn mới đọc, và chỉ từ lúc chọn. Tin của các chat đó có gửi cho AI. Người quản trị trang trên Pancake đọc được mọi tin của số Zalo này.</div>' +
    (+z.bat && !z.gd ? ztmHang('<button type="button" class="btn gh" data-zcchat style="' + ZTM_NUT + '">Chọn chat nhà cung cấp (' + (+z.so_chat || 0) + ')</button>') : '') +
    ztmHang(+z.bat ? '<button type="button" class="btn gh" data-zcluu="0" style="' + ZTM_NUT + '">Tắt</button><button type="button" class="btn" data-zcluu="1" style="' + ZTM_NUT + '">Lưu</button>' : '<button type="button" class="btn" data-zcluu="1" style="' + ZTM_NUT + '">Lưu và bật</button>');
}
/* Chọn chat được đọc và nhà cung cấp của từng chat. Lọc bằng cách ẩn dòng, không vẽ lại ô đang gõ. */
async function ztmChat() {
  var r = await ztmGoi('khung', { moi: 1 });
  if (!r) return;
  if (!r.ds.length) return toast('Pancake chưa trả khung chat nào. Thử lại sau ít phút.', 5000);
  var ten = {};
  r.ncc.forEach(function (x) { ten[x.k] = x.ten; });
  r.ds.sort(function (a, b) { return (+b.chon || 0) - (+a.chon || 0) || (b.ncc ? 1 : 0) - (a.ncc ? 1 : 0); });
  function nhan(x) { return x.ncc ? h(ten[x.ncc] || x.ncc) : 'Chưa có trong hệ thống'; }
  function dem() {
    var n = r.ds.filter(function (x) { return +x.chon; }).length;
    k.than.querySelector('[data-zkluu]').textContent = n ? 'Lưu ' + n + ' chat' : 'Lưu, không đọc chat nào';
  }
  function hien(x) { return vgbKhop([x.ten, ten[x.ncc] || ''], k.than.querySelector('#zkTim').value); }
  function dat(i) { var x = r.ds[i], d = k.than.querySelector('[data-zkd="' + i + '"]'); d.querySelector('input').checked = !!+x.chon; d.querySelector('[data-zkncc]').style.display = +x.chon ? 'flex' : 'none'; }
  var k = ztmTam('Chọn chat nhà cung cấp', async function (t) {
    var n, x, m;
    if ((n = t.closest('[data-zkk]'))) { r.ds[+n.getAttribute('data-zkk')].chon = n.checked ? 1 : 0; dat(+n.getAttribute('data-zkk')); return dem(); }
    if ((n = t.closest('[data-zkhet],[data-zkbo]'))) { m = n.hasAttribute('data-zkhet') ? 1 : 0; r.ds.forEach(function (y, i) { if (hien(y)) { y.chon = m; dat(i); } }); return dem(); }
    if ((n = t.closest('[data-zkncc]'))) {
      x = r.ds[+n.getAttribute('data-zkncc')];
      sheet('Nhà cung cấp của ' + x.ten, [{ value: '', label: 'Chưa có trong hệ thống', phu: 'Bên mới đang hỏi giá, xin mẫu' }].concat(r.ncc.map(function (y) { return { value: y.k, label: y.ten }; })), x.ncc, function (y) { x.ncc = y.value; n.querySelector('span').innerHTML = nhan(x); }, 'tim');
      return;
    }
    if (!t.closest('[data-zkluu]')) return;
    m = await ztmGoi('luu_chat', { ds: JSON.stringify(r.ds.filter(function (y) { return +y.chon; }).map(function (y) { return { k: y.k, ncc: y.ncc }; })) });
    if (!m) return;
    ZTM = m; ztmVe(); k.dong();
    toast(+m.so_chat ? 'Từ giờ hệ thống đọc ' + m.so_chat + ' chat' : 'Hệ thống không đọc chat nào', 4000);
  });
  k.than.innerHTML = '<div style="font-size:14px;line-height:1.5;color:#475467;margin-bottom:10px">Chỉ tích chat với nhà cung cấp. Chat riêng của bạn để trống thì hệ thống không đọc. Tên nhà cung cấp do hệ thống gợi ý theo tên chat, kiểm lại trước khi lưu.</div>' +
    (+r.du ? '' : '<div style="font-size:14px;color:#93370d;margin-bottom:8px">Danh sách có thể thiếu vì Pancake trả chậm.</div>') +
    '<input id="zkTim" type="text" autocomplete="off" placeholder="Tìm tên chat, nhà cung cấp" style="' + ZTM_O + '">' + ztmHang('<button type="button" class="btn gh" data-zkhet style="' + ZTM_NUT + '">Chọn tất cả</button><button type="button" class="btn gh" data-zkbo style="' + ZTM_NUT + '">Bỏ chọn tất cả</button>') +
    '<div style="max-height:46vh;overflow:auto;border:1px solid #e4e7ec;border-radius:12px;padding:0 12px;margin-top:10px">' + r.ds.map(function (x, i) {
      return '<div data-zkd="' + i + '" style="border-top:' + (i ? '1px solid #f2f4f7' : '0') + ';padding:4px 0"><label style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;cursor:pointer"><input type="checkbox" data-zkk="' + i + '"' + (+x.chon ? ' checked' : '') + ' style="width:20px;height:20px;flex:none;margin:0"><span style="flex:1;min-width:0;font-size:15px;overflow-wrap:anywhere">' + h(x.ten) + (+x.nhom ? '<span style="font-size:13px;color:#475467"> (nhóm)</span>' : '') + '</span></label>' +
        '<button type="button" data-zkncc="' + i + '" style="display:' + (+x.chon ? 'flex' : 'none') + ';align-items:center;gap:8px;width:calc(100% - 30px);min-height:44px;margin:0 0 6px 30px;padding:4px 12px;border:1px solid #d0d5dd;border-radius:10px;background:#fff;font:inherit;font-size:14px;color:#344054;text-align:left;cursor:pointer"><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + nhan(x) + '</span><b style="color:#0B7C93">Đổi</b></button></div>';
    }).join('') + '</div>' + ztmHang('<button type="button" class="btn" data-zkluu style="' + ZTM_NUT + ';min-height:50px"></button>');
  k.than.querySelector('#zkTim').oninput = function () { r.ds.forEach(function (x, i) { k.than.querySelector('[data-zkd="' + i + '"]').style.display = hien(x) ? '' : 'none'; }); };
  dem();
}


/* ---------------- Đặt trên sàn: soạn sẵn trong chi tiết đơn mua (v1145) ----------------
   Khối trong scrDonMuaXem, không phải màn mới (anh Việt chọn 28/12/2026). Hệ thống nhớ link từng món,
   chia theo kho nhận, soạn sẵn địa chỉ và thông tin hoá đơn; người bấm mua và trả tiền. */
function dsaChuHoaDon(x) {
  return [['Tên công ty', x.ten], ['Mã số thuế', x.mst], ['Địa chỉ', x.dia_chi], ['Email nhận hoá đơn', x.email]]
    .filter(function (a) { return a[1]; }).map(function (a) { return a[0] + ': ' + a[1]; }).join('\n');
}
function dsaChuDiaChi(n) { return [n.nguoi_nhan, n.dia_chi].filter(Boolean).join('\n'); }
function dsaKhoi(d) {
  var s = d.dat_san;
  if (!s) return '';
  var nut = 'min-height:44px;margin:0;font-size:14px;padding:0 14px;width:auto;flex:none;display:inline-flex;align-items:center;justify-content:center;text-decoration:none';
  return '<div class="sec">Đặt hàng trên ' + h(d.ten_ncc || d.ncc) + '</div>' +
    '<div class="card" style="padding:13px 14px;line-height:1.55"><b style="font-size:14px">Trước khi đặt, yêu cầu hoá đơn cho công ty</b>' +
    '<div style="font-size:13px;margin-top:3px">Shopee: ở trang Thanh toán, mở mục Hoá đơn điện tử, bấm Yêu cầu, chọn Công ty rồi điền thông tin dưới đây.</div>' +
    '<div style="font-size:13px;color:#4b5563;margin:4px 0 9px;white-space:pre-line;overflow-wrap:anywhere">' + h(dsaChuHoaDon(s.hoa_don)) + '</div>' +
    '<button type="button" class="btn gh" data-dsahd style="' + nut + '">Chép thông tin hoá đơn</button></div>' +
    s.nhom.map(function (n, i) {
      return '<div class="card" style="padding:13px 14px;line-height:1.55"><b style="font-size:15px">Giao về ' + h(n.kho || 'kho chưa ghi trên đơn') + '</b>' +
        (s.nhom.length > 1 ? '<div style="font-size:13px;font-weight:700;color:#92400e">Đặt riêng một lần cho kho này</div>' : '') +
        (n.dia_chi ? '<div style="font-size:13px;color:#4b5563;margin:4px 0 9px;white-space:pre-line">' + h(dsaChuDiaChi(n)) + '</div><button type="button" class="btn gh" data-dsadc="' + i + '" style="' + nut + '">Chép địa chỉ</button>'
          : '<div style="font-size:13px;color:#92400e;margin-top:4px">Mẫu in Đơn đặt hàng chưa có địa chỉ của kho này.</div>') +
        n.mon.map(function (m, j) {
          var k = i + '-' + j;
          return '<div style="display:flex;gap:11px;padding:11px 0 0;margin-top:11px;border-top:1px solid #f0f2f6">' + anhMon(m.anh) +
            '<div style="flex:1;min-width:0"><div style="font-size:14px">' + h(m.ten || m.ma) + '</div>' +
            '<div style="font-size:14px"><b>' + h(kl(m.sl, m.dvt)) + '</b> · ' + money(m.gia) + ' đ' + (m.so_dong > 1 ? ' · gộp ' + m.so_dong + ' dòng, xem lại có trùng không' : '') + '</div>' +
            (m.hang ? '<div style="font-size:13px;font-weight:700;color:#0B7C93">' + h(m.hang) + '</div>' : '') +
            (m.dan ? '<div style="font-size:13px;color:#4b5563">Dặn: ' + h(m.dan) + '</div>' : '') +
            (m.link && m.loai ? '<div style="font-size:13px">Chọn phân loại: <b>' + h(m.loai) + '</b></div>' : '') +
            '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:7px">' +
            (m.link ? '<a class="btn" href="' + h(m.link) + '" target="_blank" rel="noopener noreferrer" style="' + nut + '">Mở sản phẩm</a><button type="button" class="btn gh" data-dsalink="' + k + '" style="' + nut + '">Sửa link</button>'
              : '<button type="button" class="btn gh" data-dsalink="' + k + '" style="' + nut + '">Dán link sản phẩm</button>') +
            '</div></div></div>';
        }).join('') + '</div>';
    }).join('');
}
/* Trả true khi cú bấm thuộc khối này. */
function dsaBam(e, d) {
  var s = d.dat_san, t;
  if (!s) return false;
  if (e.target.closest('[data-dsahd]')) { hsCopy(dsaChuHoaDon(s.hoa_don), 'thông tin hoá đơn'); return true; }
  if ((t = e.target.closest('[data-dsadc]'))) { hsCopy(dsaChuDiaChi(s.nhom[Number(t.getAttribute('data-dsadc'))]), 'địa chỉ'); return true; }
  if ((t = e.target.closest('[data-dsalink]'))) {
    var v = t.getAttribute('data-dsalink').split('-');
    dsaHopLink(d, s.nhom[Number(v[0])].mon[Number(v[1])]);
    return true;
  }
  return false;
}
function dsaHopLink(d, m) {
  var o = 'style="width:100%;height:46px;font-size:16px;font-weight:400;text-align:left;margin:6px 0 12px;padding:0 12px"', dangGui = false;
  var k = hopKhung('Link sản phẩm', '<div style="font-size:14px;line-height:1.5;margin-bottom:12px"><b>' + h(m.ten || m.ma) + '</b><br>Mở đúng sản phẩm trên sàn, bấm Chia sẻ, chọn Sao chép liên kết rồi dán vào đây. Lần sau hệ thống tự nhớ.</div>' +
    '<label for="dsaLink" style="font-size:14px;font-weight:700">Link sản phẩm</label><input class="tin" id="dsaLink" autocomplete="off" value="' + h(m.link) + '" ' + o + '>' +
    '<label for="dsaLoai" style="font-size:14px;font-weight:700">Phân loại cần chọn (không bắt buộc)</label><input class="tin" id="dsaLoai" maxlength="140" autocomplete="off" placeholder="Ví dụ: chai 900 ml" value="' + h(m.loai) + '" ' + o + '>' +
    '<div data-dsaloi role="alert" style="color:#b3261e;font-size:14px;font-weight:700"></div>',
    '<button class="btn gh" data-dsathoi style="flex:1;margin:0">Thôi</button><button class="btn" data-dsaluu style="flex:2;margin:0">Lưu link</button>');
  k.ov.onclick = function (e) { if (e.target === k.ov && !dangGui) k.dong(); };
  k.box.onclick = async function (e) {
    if (dangGui) return;
    if (e.target.closest('.x') || e.target.closest('[data-dsathoi]')) return k.dong();
    if (!e.target.closest('[data-dsaluu]')) return;
    var link = k.box.querySelector('#dsaLink').value.trim(), loi = k.box.querySelector('[data-dsaloi]');
    if (!link && !m.link) { loi.textContent = 'Chưa dán link.'; return; }
    dangGui = true; loi.textContent = ''; busy(1);
    try { await api('vagabond.dat_san.luu_link', { ncc: d.ncc, mon: m.ma, link: link, loai: k.box.querySelector('#dsaLoai').value }); }
    catch (x) { dangGui = false; busy(0); loi.textContent = errMsg(x); return; }
    busy(0); k.dong(); toast(link ? 'Đã nhớ link.' : 'Đã bỏ link.', 2500);
    if (poXem === d.name) go(scrDonMuaXem, true);
  };
}

/* Sửa giá, tên hàng (Thu mua báo 28/12/2026: đơn matcha hạng F50 mang tên và giá của hạng khác mà không sửa được).
   Hộp dùng chung cho dòng đơn mua và Gom yêu cầu mua, không phải màn mới. o = { ten, dvt, gia, gom, hang: tên đang
   ghi hoặc null khi chỉ sửa giá, lua: [{ten, gia, ngay, khac_hang, dd, hieu, moi}], dd: ô chữ Nhãn hiệu, Xuất xứ, Quy cách của
   tên đang ghi, null khi không sửa được ở đây (bao bì), qc: ô Quy cách của mã bao bì, moi: đang là hàng chưa có hoá đơn,
   themDuoc: được ghi thêm nhãn hiệu khác cùng tên hàng này, luu: async (giá, tên, các ô đã sửa hoặc null khi người bấm
   không sửa ô nào, st) }. st = { hieu: nhãn hiệu của lựa chọn vừa chọn, moi, them, bo: đủ ba ô, qc: [cũ, mới] hoặc null }. */
var SG_DD = [['Nhãn hiệu', 'Ví dụ: Meiji'], ['Xuất xứ', 'Ghi theo vỏ hộp, ví dụ: Nhật Bản'], ['Quy cách', 'Ví dụ: Hộp 946 ml']];
function sgHop(o) {
  /* Ô chỉ hiện hai số lẻ. goc giữ giá đủ số lẻ: người dùng không gõ lại thì gửi đúng giá đó, không gửi số đã làm tròn (Codex #1161). */
  var dd = o.dd == null ? null : sgDoc(o.dd);
  var hang = o.hang, moi = o.moi ? 1 : 0, hieu = null, them = 0, truoc = null, dangGui = false, coHang = o.hang != null, coQc = o.qc != null, goc = o.gia > 0 ? o.gia : 0;
  function hien(g) { return Math.round(g * 100) / 100; }
  var k = hopKhung(coHang ? 'Sửa giá, tên hàng' : dd ? 'Sửa giá, nhãn hiệu' : coQc ? 'Sửa giá, quy cách' : 'Sửa giá mua', '<div style="font-size:14.5px;font-weight:700;line-height:1.45;margin-bottom:12px">' + h(o.ten) + '</div>' +
    (coHang ? '<div style="font-size:14px;font-weight:700">Tên hàng nhà cung cấp</div><button type="button" data-sgten style="display:flex;gap:8px;align-items:center;width:100%;min-height:48px;margin:6px 0 14px;padding:8px 12px;border:1.5px solid #d7dce5;border-radius:11px;background:#fff;font:inherit;font-size:15px;text-align:left"></button>' : '') +
    '<label for="sgGia" style="font-size:14px;font-weight:700">Giá mỗi ' + h(o.dvt) + (o.gom ? ', đã gồm VAT' : ', chưa VAT') + '</label>' +
    '<input class="tin" id="sgGia" type="text" data-oso="1" inputmode="decimal" autocomplete="off" value="' + (goc ? hien(goc) : '') + '" style="box-sizing:border-box;width:100%;height:48px;font-size:17px;text-align:right;margin:6px 0 8px;padding:0 12px">' +
    (dd ? '<div data-sgkhoidd' + (coHang && !hang && !moi ? ' hidden' : '') + '>' + SG_DD.map(function (x, i) {
      return '<label for="sgDd' + i + '" style="display:block;font-size:14px;font-weight:700;margin-top:6px">' + x[0] + '</label>' +
        '<input class="tin" id="sgDd' + i + '" maxlength="100" autocomplete="off" placeholder="' + x[1] + '" value="' + h(dd[i]) + '" style="box-sizing:border-box;width:100%;height:48px;font-size:16px;font-weight:400;text-align:left;margin:4px 0;padding:0 12px">';
    }).join('') + '<div data-sgnhac style="font-size:13px;line-height:1.5;color:#5a6070;margin:2px 0 4px"></div>' +
      '<button type="button" data-sgthem style="min-height:44px;border:0;background:none;color:#0B7C93;font:inherit;font-size:13.5px;font-weight:700;padding:0;text-align:left"></button></div>' : '') +
    (coQc ? '<label for="sgQc" style="display:block;font-size:14px;font-weight:700;margin-top:6px">Quy cách</label>' +
      '<textarea class="nt" id="sgQc" rows="3" maxlength="140" placeholder="Ví dụ: 150x150x150 mm, Ivory 350gsm, in 2 màu 1 mặt" style="box-sizing:border-box;width:100%;font-size:16px;line-height:1.45;margin:4px 0">' + h(o.qc) + '</textarea>' +
      '<div style="font-size:13px;line-height:1.5;color:#5a6070;margin:2px 0 8px">Ghi kích thước, chất liệu, in ấn, cách nhau dấu phẩy. Lưu vào mã hàng, mọi đơn sau tự theo. Mã đã gom vào mã chung mà để trống thì theo quy cách của mã chung.</div>' : '') +
    '<div data-sgloi role="alert" style="color:#b3261e;font-size:14px;font-weight:700;line-height:1.45"></div>',
    '<button class="btn gh" data-sgthoi style="flex:1;margin:0">Thôi</button><button class="btn" data-sgluu style="flex:2;margin:0">Lưu</button>');
  var gia = k.box.querySelector('#sgGia'), loi = k.box.querySelector('[data-sgloi]');
  function oDd(v) { v.forEach(function (x, i) { k.box.querySelector('#sgDd' + i).value = x; }); }
  function veTen() {
    if (dd) {
      k.box.querySelector('[data-sgkhoidd]').hidden = coHang && !hang && !moi;
      k.box.querySelector('[data-sgnhac]').textContent = them ? 'Nhãn hiệu mới, cùng tên trên hoá đơn. Nhãn hiệu cũ vẫn còn trong danh sách để chọn. Xuất xứ để trống thì theo hàng cùng nhãn hiệu đã ghi trước.'
        : hang || o.themDuoc ? 'In dưới tên món trên đơn gửi nhà cung cấp. Ghi một lần, đơn sau tự điền.' : 'Hàng chưa có hoá đơn thì ghi Nhãn hiệu ở đây. In trên đơn gửi nhà cung cấp, đơn sau chọn lại được.';
      var nut = k.box.querySelector('[data-sgthem]');
      nut.hidden = coHang ? !hang : !o.themDuoc;
      nut.textContent = them ? 'Thôi, sửa nhãn hiệu đang có' : '＋ Thêm nhãn hiệu khác cùng tên này';
    }
    if (coHang) k.box.querySelector('[data-sgten]').innerHTML = '<span style="flex:1;min-width:0;word-break:break-word">' + h(hang || (moi ? 'Hàng chưa có hoá đơn' : 'Không ghi tên hàng')) + '</span><span style="color:#0B7C93;font-size:13px;flex:none">Đổi</span>';
  }
  veTen();
  k.ov.onclick = function (e) { if (e.target === k.ov && !dangGui) k.dong(); };
  k.box.onclick = async function (e) {
    if (dangGui) return;
    if (e.target.closest('.x') || e.target.closest('[data-sgthoi]')) return k.dong();
    if (e.target.closest('[data-sgthem]')) {
      /* Giữ quy cách đang ghi vì cùng một loại hàng; nhãn hiệu, xuất xứ thì ghi mới. */
      if (them) { them = 0; dd = truoc; } else { them = 1; truoc = dd; dd = ['', '', dd[2]]; }
      oDd(dd);
      return veTen();
    }
    if (e.target.closest('[data-sgten]')) {
      var c = await hoiChon('Mua hàng nào?', h(o.ten) + '. Tên đúng như nhà cung cấp ghi trên hoá đơn.', sgLuaChon(o.lua, function (x) { return (x.gia ? money(x.gia) + ' đ/' + o.dvt : 'chưa có giá để điền') + (x.ngay ? (x.moi ? ' · đặt ' : ' · mua ') + dmy(x.ngay) : ''); }, dd));
      if (c == null || c === '') return;
      var x = c === 'khong' || c === 'moi' ? null : o.lua[+c];
      hang = x ? x.ten : ''; them = 0;
      moi = c === 'moi' || (x && x.moi) ? 1 : 0;
      hieu = c === 'moi' ? '' : x && x.hieu != null ? x.hieu : null;
      if (x && x.gia > 0) { goc = x.gia; gia.value = String(hien(goc)); }
      if (dd) {
        dd = sgDoc(x ? x.dd : '');
        oDd(dd);
      }
      return veTen();
    }
    if (!e.target.closest('[data-sgluu]')) return;
    var v = Number(gia.value);
    if (goc && v === hien(goc)) v = goc;
    if (!(v > 0)) { loi.textContent = 'Gõ giá mua lớn hơn 0.'; return; }
    var st = { hieu: hieu, moi: moi, them: them, bo: null, qc: null }, sua = sgDaSua(k, dd);
    if (dd) {
      st.bo = SG_DD.reduce(function (r, x, i) { r[x[0]] = k.box.querySelector('#sgDd' + i).value.replace(/\s+/g, ' ').trim(); return r; }, {});
      /* Thêm nhãn hiệu hay vừa chọn hàng mới khác: gửi đủ các ô đang thấy, máy chủ không có chữ cũ nào để suy ra (Codex #1208). */
      if (them || (moi && hieu != null)) sua = SG_DD.reduce(function (r, x) { if (st.bo[x[0]]) r[x[0]] = ['', st.bo[x[0]]]; return r; }, {});
      if (!st.bo['Nhãn hiệu'] && (moi || them || (!coHang && !o.themDuoc && sua))) { loi.textContent = 'Ghi Nhãn hiệu rồi lưu.'; return; }
    }
    if (coQc) {
      var qc = k.box.querySelector('#sgQc').value.replace(/\s+/g, ' ').trim();
      if (qc !== o.qc) st.qc = [o.qc, qc];
    }
    dangGui = true; loi.textContent = '';
    try { await o.luu(v, hang, sua, st); }
    catch (x2) { dangGui = false; loi.textContent = errMsg(x2); return; }
    k.dong();
  };
  return k;
}
/* THUẦN: ba ô Nhãn hiệu, Xuất xứ, Quy cách đọc từ ô chữ. */
function sgDoc(chu) {
  var co = {};
  ddhDoc(chu).forEach(function (x) { co[x[0]] = x[1]; });
  return SG_DD.map(function (x) { return co[x[0]] || ''; });
}
/* Các ô đã sửa trên hộp: { nhãn: [chữ lúc mở, chữ mới] }, null khi không ô nào khác lúc mở. Chỉ gửi ô đã sửa để không
   ghi đè ô người khác vừa ghi; chữ lúc mở để máy chủ biết hai người có sửa cùng một ô không (Codex #1187). */
function sgDaSua(k, dd) {
  if (!dd) return null;
  var moi = dd.map(function (x, i) { return k.box.querySelector('#sgDd' + i).value.trim(); });
  if (moi.join('\n') === dd.join('\n')) return null;
  return SG_DD.reduce(function (o, x, i) { if (moi[i] !== dd[i]) o[x[0]] = [dd[i], moi[i]]; return o; }, {});
}
/* THUẦN: ba ô thành { nhãn: chữ } và ngược lại thành ô chữ. */
function sgBo(chu) { var v = sgDoc(chu); return SG_DD.reduce(function (r, x, i) { r[x[0]] = v[i]; return r; }, {}); }
function sgChuBo(bo) { return SG_DD.filter(function (x) { return bo[x[0]]; }).map(function (x) { return x[0] + ': ' + bo[x[0]]; }).join('\n'); }
/* THUẦN: các lựa chọn tên hàng cho hộp chọn, luôn có Không ghi tên hàng. moiDuoc: được ghi hàng chưa có trong danh sách.
   Hai nhãn hiệu cùng một tên thì nhãn hiệu đứng trước; hàng chưa có hoá đơn thì gọi bằng nhãn hiệu, quy cách. */
function sgLuaChon(ds, moTa, moiDuoc) {
  return (ds || []).map(function (x, i) {
    var b = x.moi || x.hieu != null ? sgBo(x.dd) : {};
    return { k: String(i), nhan: x.moi ? [b['Nhãn hiệu'], b['Quy cách']].filter(Boolean).join(', ') : x.hieu ? x.hieu + ': ' + x.ten : x.ten,
      mo_ta: (x.khac_hang ? 'Ghi hạng khác với món này · ' : '') + (x.moi ? 'Chưa có hoá đơn · ' : '') + moTa(x) };
  }).concat(moiDuoc ? [{ k: 'moi', nhan: 'Hàng chưa có trong danh sách', mo_ta: 'Mua nhãn hiệu mới: ghi nhãn hiệu, xuất xứ, quy cách theo vỏ hộp' }] : [])
    .concat([{ k: 'khong', nhan: 'Không ghi tên hàng', mo_ta: 'Đơn chỉ ghi tên món' }]);
}
async function sgMoDon(d, m) {
  var r;
  busy(1);
  try { r = await api('vagabond.sua_don_mua.xem', { don: d.name, dong: m.dong }); }
  catch (e) { toast(errMsg(e), 7000); return; }
  finally { busy(0); }
  sgHop({ ten: m.ten || m.ma, dvt: m.dvt, gia: m.gia, gom: r.gom, hang: m.hang || '', lua: r.hang, dd: r.dd_sua ? r.dd || '' : null, qc: r.dd_sua ? null : r.qc,
    moi: r.dd_sua && !m.hang && sgDoc(r.dd)[0] ? 1 : 0, luu: async function (gia, ten, dd, st) {
      var gui = { don: d.name, dong: m.dong, gia: gia, ten: ten, gia_cu: m.gia, ten_cu: m.hang || '' };
      if (dd) gui.dac_diem = JSON.stringify(dd);
      if (st.hieu != null) gui.hieu = st.hieu;
      if (!ten) gui.moi = st.moi;
      if (st.them) gui.them = 1;
      if (st.qc) gui.quy_cach = JSON.stringify(st.qc);
      busy(1);
      var kq;
      try { kq = await api('vagabond.sua_don_mua.sua', gui); }
      finally { busy(0); }
      toast((kq && kq.nho === 0 ? 'Đơn này đã ghi đúng, nhưng tên hàng chưa nối với nhà cung cấp nên đơn sau chưa tự điền. ' : '') + ((d.gui_thu || {}).trang_thai ? 'Đã sửa. Đơn này đã gửi thư rồi, nhớ gửi lại bản mới cho nhà cung cấp.' : 'Đã sửa đơn ' + d.name), 6000);
      if (poXem === d.name) go(scrDonMuaXem, true);
    } });
}

/* Dòng mã chứng từ đã nối. Quá ba mã thì chỉ hiện hai mã đầu và số còn lại, chạm mới mở đủ (AGENTS điều 17). */
function poMaNoi(nhan, ds, rong) {
  ds = ds || [];
  var dam = function (x) { return '<b>' + x.map(h).join(', ') + '</b>'; };
  if (!ds.length) return '<div>' + nhan + ': <span style="color:#b45309">' + rong + '</span></div>';
  if (ds.length <= 3) return '<div>' + nhan + ': ' + dam(ds) + '</div>';
  return '<div>' + nhan + ' (' + ds.length + '): ' + dam(ds.slice(0, 2)) + ' và ' + (ds.length - 2) + ' nữa</div>' +
    '<details><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;font-size:13.5px;color:#0B7C93">Xem đủ ' + ds.length + ' mã</summary>' +
    '<div style="padding-bottom:8px">' + ds.map(function (x) { return '<div><b>' + h(x) + '</b></div>'; }).join('') + '</div></details>';
}

/* Đơn mua, hoá đơn của việc đặt in: in cái gì, cho ai, để Kế toán biết mục đích mà hạch toán (dat_in.cua_don). */
function vinKhoi(ds) {
  return (ds || []).map(function (x) {
    return '<div style="margin-top:9px;background:#f2f7f8;border:1.5px solid #cfe1e6;border-radius:9px;padding:10px 12px;font-size:14px;line-height:1.5;color:#33505a;overflow-wrap:anywhere">🖨️ Đặt in <b>' + h(x.ten) + '</b><br>In cho ai: <b>' +
      h([x.cho || 'chưa ghi', x.don_khach].filter(Boolean).join(', ')) + '</b>' + (x.muc_dich ? '<br>Mục đích: ' + h(x.muc_dich) : '') + '</div>';
  }).join('');
}
async function scrDonMuaXem() {
  frame('Đơn mua hàng', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.mua_hang.xem_po', { name: poXem }); }
  catch (e) { frame('Đơn mua hàng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }

  /* v1142: một kho thì ghi ở đầu đơn, nhiều kho (đơn cũ, đơn lập trên Desk) thì ghi dưới từng món. */
  var khoNhan = d.mon.map(function (m) { return m.kho; }).filter(function (k, i, ds) { return k && ds.indexOf(k) === i; });
  var html = gduKhoi(d) + ntlKhoi(d) + '<div class="card" style="padding:13px 14px;line-height:1.7">' +
    '<b style="font-size:15px">' + h(d.ten_ncc || d.ncc) + '</b>' +
    '<div style="font-size:12.5px;color:#6b7280">' + h(d.name) + ' · đặt ngày ' + ngayNgan(d.ngay) +
    (d.hen ? ' · hẹn giao ' + ngayNgan(d.hen) : '') + (d.hen_lai ? ' · hẹn lại ' + ngayNgan(d.hen_lai) : '') + '</div>' +
    (khoNhan.length ? '<div style="font-size:13px;margin-top:6px">Giao về <b>' + h(pvRutGon(khoNhan, 2, 'kho')) + '</b></div>' : '') +
    (d.khong_kho ? '<div style="font-size:14px;margin-top:6px">Hàng in để tặng: ghi thẳng chi phí, không nhập kho · đã lên hoá đơn <b>' + Math.round(d.da_hoa_don) + '%</b></div>' :
    '<div style="font-size:13px;margin-top:6px">Đã nhận <b>' + Math.round(d.da_nhan) + '%</b> · đã lên hoá đơn <b>' + Math.round(d.da_hoa_don) + '%</b></div>') +
    (d.docstatus === 0 && !d.giao_du
      ? '<div style="margin-top:9px;background:#f2f7f8;border:1.5px solid #cfe1e6;border-radius:9px;padding:10px 12px;font-size:14px;line-height:1.5;color:#33505a">Đơn đang là bản nháp, chưa có hiệu lực. Kiểm giá, thuế, hồ sơ rồi bấm Xác nhận đơn mua.</div>'
      : d.con_nhan > 0.0001 && !d.giao_du && !d.khong_kho
      ? '<div style="margin-top:9px;background:#fff6e5;border:1.5px solid #fde3a7;border-radius:9px;padding:10px 12px;font-size:13px;color:#8a5b00">' +
        'Đơn này còn nợ <b>' + money(d.con_nhan) + '</b> đơn vị của <b>' + d.so_mon_con + ' món</b>. Kho vào màn Nhập kho, tab "Còn phải nhận" để nhận đợt tiếp theo.</div>'
      : '') +
    (d.vuot ? '<div style="margin-top:9px;background:#fff6e5;border:1.5px solid #fde3a7;border-radius:9px;padding:10px 12px;font-size:13.5px;line-height:1.5;color:#8a5b00"><b>Đặt nhiều hơn số cần tới hết mùa.</b><br>' + h(d.vuot.ai) + ': ' + h(d.vuot.ly_do || 'chưa ghi lý do') + '</div>' : '') +
    dcDonNay(d) + vinKhoi(d.viec_in) +
    '</div>';

  html += dsaKhoi(d) + '<div class="sec">Mặt hàng</div><div class="card" style="padding:6px 14px">' +
    d.mon.map(function (m) {
      return '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 10px;padding:8px 0;border-bottom:1px solid #f0f2f6">' +
        '<div style="flex:1;min-width:0">' + h(m.ten || m.ma) +
        ddhDong(m) + hdmDong(m) +
        nhkGiao({ giao: m.giao, dan: m.dan }) +
        (khoNhan.length > 1 && m.kho ? '<div style="font-size:13px;font-weight:700">Giao về ' + h(m.kho) + '</div>' : '') +
        '<div style="color:#5a6070;font-size:13px">đặt ' + h(kl(m.sl, m.dvt)) +
        (d.khong_kho ? '' : ' · đã nhận ' + h(kl(m.da_nhan, m.dvt))) +
        (m.con_lai > 0.0001 && !d.khong_kho ? ' · <b style="color:#b45309">còn ' + h(kl(m.con_lai, m.dvt)) + '</b>' : '') +
        ' · ' + money(m.gia) + ' đ</div></div>' +
        '<div style="text-align:right;flex:none"><b style="white-space:nowrap">' + money(m.tien) + '</b>' +
        (d.khoa_sua === '' ? '<br><button type="button" data-sgdong="' + h(m.dong) + '" style="min-height:44px;min-width:44px;border:0;background:none;color:#0B7C93;font:inherit;font-size:13.5px;font-weight:700;padding:0">Sửa</button>' : '') + '</div>' + (m.nen_vi ? '<div style="flex:1 1 100%;color:#5a6070;font-size:13px;line-height:1.45">' + h(m.nen_vi) + '</div>' : '') + '</div>';
    }).join('') +
    (d.khoa_sua && d.con_nhan > 0.0001 && d.docstatus < 2 ? '<div style="font-size:13px;line-height:1.5;color:#5a6070;padding:8px 0">' + h(d.khoa_sua) + '</div>' : '') +
    '<div style="display:flex;justify-content:space-between;padding:9px 0;color:#5a6070"><span>Tiền hàng</span><span>' + money(d.tong_hang) + ' đ</span></div>' +
    bgmDongThue(d.thue_dong, d.docstatus === 0 ? ' <button type="button" data-bgmdoithue style="border:0;background:none;font:inherit;font-weight:700;color:#0B7C93;min-height:44px;padding:0 10px;cursor:pointer">Đổi</button>' : '') +
    '<div style="display:flex;justify-content:space-between;padding:9px 0;font-size:16px"><b>Tổng cộng</b><b>' + money(d.tong) + ' đ</b></div></div>';

  if ((d.lich_su_nhan || []).length) {
    html += '<div class="sec">Các đợt đã nhận hàng</div><div class="card" style="padding:6px 14px">' +
      d.lich_su_nhan.map(function (x) {
        return '<div style="display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid #f0f2f6">' +
          '<div style="flex:1;min-width:0">Đợt ' + x.dot + ' · ' + ngayNgan(x.ngay) +
          '<div style="color:#5a6070;font-size:13px">Phiếu ' + h(x.name) + '</div>' + pgAnhNhan(x.anh) + '</div>' +
          '<b style="white-space:nowrap">' + x.so_mon + ' món · ' + money(x.sl) + '</b></div>';
      }).join('') + '</div>';
  }

  /* Thu gui nha cung cap. Dat TRUOC muc "Da noi voi" vi khi mot don khong
     toi tay nha cung cap thi day la thu dau tien nguoi ta can biet. */
  var gt = d.gui_thu || {};
  if (gt.trang_thai) {
    var loi = gt.trang_thai === 'Gửi lỗi';
    html += '<div class="sec">Thư gửi nhà cung cấp</div>' +
      '<div class="card" style="padding:12px 14px">' +
      '<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">' +
      thuChip(gt.trang_thai) +
      (gt.so_thu > 1 ? '<span style="font-size:12px;color:#98a2b3">' + gt.so_thu + ' lá thư</span>' : '') +
      /* Cham hoi: bam vao la ra day du, khong bam thi khong chiem cho. */
      '<span data-thugiaithich style="cursor:pointer;font-size:12px;color:#0B7C93;font-weight:700" title="Bấm để xem giải thích">❔</span>' +
      '</div>' +
      '<div id="thuNhac" style="display:none;margin-top:9px;background:' +
      (loi ? '#fff1f0;border:1.5px solid #fecdca;color:#7a271a' : '#f2f7f8;border:1.5px solid #d6e6ea;color:#33505a') +
      ';border-radius:9px;padding:10px 12px;font-size:13px;line-height:1.65">' +
      h(gt.nhac || '') +
      (loi ? '<div style="margin-top:7px;font-size:12.5px">Báo bộ phận kỹ thuật kèm mã đơn <b>' + h(d.name) + '</b>.</div>' : '') +
      '</div></div>';
  }

  html += bgmHoSo(d);
  html += '<div class="sec">Đã nối với</div><div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.8">' +
    (d.khong_kho ? '' : poMaNoi('Phiếu nhập kho', d.phieu_nhap, 'chưa có phiếu nào')) +
    poMaNoi('Hoá đơn mua', d.hoa_don, (d.hoa_don_nhap || []).length ? 'chưa ghi sổ' : 'chưa có hoá đơn nào') +
    /* v1186: hoá đơn đã nối mà Kế toán chưa ghi sổ thì nói rõ, để Thu mua khỏi đi tìm. */
    ((d.hoa_don_nhap || []).length ? poMaNoi('Hoá đơn chờ Kế toán ghi sổ', d.hoa_don_nhap) : '') +
    '</div>';

  var bx = frame('Đơn mua hàng', html, d.docstatus === 0 && !d.giao_du ? { footer: '<button type="button" class="btn" id="bgmXn" style="margin:0">Xác nhận đơn mua</button>' } : undefined);
  if (d.docstatus === 0 && !d.giao_du) document.getElementById('bgmXn').onclick = function () { bgmXacNhan(d); };
  bx.onclick = async function (e) {
    var pg = e.target.closest('[data-pganh]');
    if (pg) return rndXemAnh(pg.getAttribute('data-pganh'));
    var sg = e.target.closest('[data-sgdong]');
    if (sg) return sgMoDon(d, d.mon.filter(function (m) { return m.dong === sg.getAttribute('data-sgdong'); })[0]);
    if (e.target.closest('[data-bgmdoithue]')) return bgmDoiThue(d);
    if (e.target.closest('[data-bgmthem]')) return bgmThemHoSo(d);
    if (e.target.closest('[data-bgmhsthem]')) { document.getElementById('bgmHsThem').innerHTML = d.ho_so.slice(BGM_HS).map(bgmDongTep).join(''); return; }
    if (dsaBam(e, d)) return;
    var tl = await ntlBam(e, d);
    if (tl !== null) { if (tl) go(scrDonMuaXem, true); return; }
    var du = await gduBam(e);
    if (du !== null) { if (du) go(scrDonMuaXem, true); return; }
    var xong = await dcBam(e);
    if (xong !== null) { if (xong) go(scrDonMuaXem, true); return; }
    if (!e.target.closest('[data-thugiaithich]')) return;
    var n = document.getElementById('thuNhac');
    if (n) n.style.display = n.style.display === 'none' ? 'block' : 'none';
  };
}


/* ---------------- Soạn đơn mua từ báo giá, thuế suất, hồ sơ của đơn (v1056)

   Anh Việt 25/12/2026: đơn nào cũng phải có dòng thuế, không thuế thì ghi KCT; tờ báo giá thả vào
   là hệ thống soạn sẵn đơn. Máy chủ: vagabond/bao_gia_mua.py. Mọi con số tổng trên các màn này do
   máy chủ trả về (ERPNext tính), ở đây không cộng lại.

   Tiền tố bgm. BGM = { ma: mã lượt đọc, tep: [{url, ten}], tt: 'dang' | 'xong' | 'loi', loi, d: bản soạn }. */
var BGM = null;
var BGM_THUE = [['10%', '10%'], ['8%', '8%'], ['5%', '5%'], ['0%', '0%'], ['Không chịu thuế (KCT)', 'Không chịu thuế (KCT)'], ['Mỗi món một mức', 'Mỗi món một mức']];
var BGM_NHIEU = 'Mỗi món một mức', BGM_CHUA = 'Chưa chọn';
var BGM_GIAY = [['bao-gia', 'Báo giá'], ['hop-dong', 'Hợp đồng'], ['mau-da-duyet', 'Mẫu đã duyệt'], ['giao-hang', 'Biên bản giao hàng'], ['hoa-don', 'Hoá đơn'], ['chung-tu', 'Chứng từ khác']];
var BGM_O = 'box-sizing:border-box;width:100%;min-height:46px;padding:8px 11px;border:1.5px solid #d7dce5;border-radius:11px;font:inherit;font-size:16px;background:#fff;text-align:right;margin-top:4px';

function bgmDong(a, b, k) {
  return '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:36px;font-size:15px;color:#374151;' + (k || '') + '"><span>' + a + '</span><span style="white-space:nowrap">' + b + '</span></div>';
}
function bgmChip(ten, gt, chu, on) {
  return '<button type="button" class="chip' + (on ? ' on' : '') + '" data-' + ten + '="' + h(gt) + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="min-height:44px">' + h(chu) + '</button>';
}
/* Dòng thuế dùng chung cho chi tiết đơn và bước kiểm: luôn có, kể cả 0 đ. */
function bgmDongThue(t, nut) {
  t = t || { nhan: 'chưa chọn', tien: 0, thieu: 1 };
  return bgmDong('Thuế GTGT (' + h(t.nhan) + ')' + (nut || ''), money(t.tien) + ' đ', t.thieu ? 'color:#8a5b00;background:#fff6e5;border-radius:9px;padding:2px 9px;margin:0 -9px;' : '') +
    (t.phi ? bgmDong('Phí khác', money(t.phi) + ' đ') : '');
}
/* Khối chọn thuế: t = {chon, gom, mon: [{ten, thue}]}. Dùng ở bước kiểm và ở hộp Đổi thuế suất của đơn nháp. */
function bgmKhoiThue(t) {
  var coThue = t.chon && t.chon !== BGM_CHUA && t.chon.indexOf('KCT') < 0;
  return '<div class="chips" style="flex-wrap:wrap;overflow:visible;padding:0">' + BGM_THUE.map(function (x) { return bgmChip('bgmthue', x[0], x[1], t.chon === x[0]); }).join('') + '</div>' +
    (coThue ? '<div style="font-size:13.5px;color:#4b5563;margin:12px 0 6px">Đơn giá đang ghi là giá</div><div class="chips" style="flex-wrap:wrap;overflow:visible;padding:0">' +
      bgmChip('bgmgom', '0', 'Chưa gồm VAT', !t.gom) + bgmChip('bgmgom', '1', 'Đã gồm VAT', !!t.gom) + '</div>' : '') +
    (t.chon === BGM_NHIEU ? t.mon.map(function (m, i) {
      return '<div style="border-top:1px solid #f0f2f6;margin-top:12px;padding-top:10px"><div style="font-size:14px;font-weight:700">' + h(m.ten || m.viet) +
        (m.thue ? '' : ' <span class="st w">Chưa chọn</span>') + '</div><div class="chips" style="flex-wrap:wrap;overflow:visible;padding:6px 0 0">' +
        BGM_THUE.slice(0, 5).map(function (x) { return bgmChip('bgmmuc', i + '|' + x[0], x[0].indexOf('KCT') >= 0 ? 'KCT' : x[1], m.thue === x[0]); }).join('') + '</div></div>';
    }).join('') : '');
}
/* Bấm trong khối thuế: đổi thẳng vào t, trả true nếu có đổi. */
function bgmBamThue(e, t) {
  var n = e.target.closest('[data-bgmthue],[data-bgmgom],[data-bgmmuc]');
  if (!n) return false;
  if (n.hasAttribute('data-bgmthue')) t.chon = n.getAttribute('data-bgmthue');
  else if (n.hasAttribute('data-bgmgom')) t.gom = Number(n.getAttribute('data-bgmgom'));
  else { var p = n.getAttribute('data-bgmmuc').split('|'); t.mon[Number(p[0])].thue = p[1]; }
  return true;
}

/* Chọn tệp rồi gửi: từng tệp một, xong hết mới xếp lượt đọc. */
async function bgmChonTep(ds) {
  var cac = Array.prototype.slice.call(ds || []);
  if (!cac.length) return;
  if (cac.length > 5) return baoTin('Mỗi lần đọc tối đa 5 tệp của MỘT báo giá.');
  var nang = cac.filter(function (f) { return !tdkLaAnh(f.name) && f.size > 4 * 1048576; })[0];
  if (nang) return baoTin('Tệp ' + nang.name + ' nặng quá 4 MB. Chụp ảnh các trang có giá rồi chọn lại.');
  var tep = [];
  busy(1);
  try { for (var i = 0; i < cac.length; i++) tep.push(await tdkMotTep(cac[i], 'baogia')); }
  catch (e) { toast(errMsg(e), 7000); return; }
  finally { busy(0); }
  await bgmDoc(tep);
}
/* brief: việc in đã duyệt giá mà đơn này soạn từ đó (75-bai-dang.js, dat_in.py). */
async function bgmDoc(tep, brief, soan) {
  busy(1);
  try {
    var r = await api('vagabond.bao_gia_mua.doc_bao_gia', { urls: JSON.stringify(tep.map(function (t) { return t.url; })), in_an: brief ? 1 : 0 });
    BGM = { ma: r.ma, tep: tep, tt: 'dang', loi: '', d: null, brief: brief || '', soan: soan || null };
  } catch (e) { toast(errMsg(e), 7000); return; }
  finally { busy(0); }
  go(scrDonBaoGia, S.stack[S.stack.length - 1] === scrDonBaoGia);
}
/* Giá in vừa duyệt: bản soạn dựng từ chính báo giá đã duyệt (dat_in.soan_don), không chờ đọc tờ giấy.
   BGM.san = 1: tờ báo giá còn nằm trong brief, máy chủ tự chép sang đơn lúc lưu. */
async function bgmTuBrief(ma) {
  var r, top = S.stack[S.stack.length - 1];
  busy(1);
  try { r = await api('vagabond.dat_in.soan_don', { ma: ma }); } catch (e) { return baoTin(errMsg(e)); } finally { busy(0); }
  if (S.stack[S.stack.length - 1] !== top) return;
  BGM = { ma: 'in:' + ma, tep: r.tep, tt: 'xong', loi: '', d: r.d, brief: ma, san: 1, soan: { ten: r.ten, doc_duoc: r.doc_duoc, tao_ma: r.tao_ma, nhom: r.nhom, kho: r.kho, tang: r.tang, nguon: r.nguon, chon: r.d.mon[0].chon } };
  go(scrDonBaoGia);
}
function bgmThemMon() {
  var s = BGM.soan || {}, co = BGM.d.mon.map(function (m) { return m.ma; });
  BGM.d.mon.push({ viet: s.ten || BGM.d.mon[0].viet, dvt_viet: 'cái', sl: '', gia: null, thue: '', ma: '', ten: '', dvt: '', dvts: [], nhac: [],
    chon: (s.chon || []).filter(function (c) { return co.indexOf(c.ma) < 0; }) });
  bgmTinh(1); scrDonBaoGia();
}
/* Chưa có mã thì mở đúng màn Danh mục sản phẩm đã điền sẵn; tạo xong tự quay lại đơn với mã mới (dmTao). */
function bgmMoMa(m) {
  var s = BGM.soan || {};
  dmVe = { nhom: s.nhom || '', loai: 'nvl', ten: m.viet, quy_cach: s.kho || '', gia: '', bep: '', mo_ta: '', dvt: '', tien_to: '' };
  dmVuaTao = null; dmKq = null; dmSau = m;
  go(scrDanhMuc);
}
async function bgmCho(ma) {
  for (var i = 0; i < 90; i++) {
    await new Promise(function (ok) { setTimeout(ok, i < 5 ? 1500 : 3000); });
    if (!BGM || BGM.ma !== ma || !document.getElementById('bgmCho')) return;
    var r;
    try { r = await api('vagabond.bao_gia_mua.ket_qua', { ma: ma }); } catch (e) { continue; }
    if (!BGM || BGM.ma !== ma || r.trang_thai === 'dang') continue;
    BGM.tt = r.trang_thai; BGM.loi = r.loi || ''; BGM.d = r.kq || null;
    if (document.getElementById('bgmCho')) scrDonBaoGia();
    return;
  }
  if (BGM && BGM.ma === ma) { BGM.tt = 'loi'; BGM.loi = 'Đọc lâu quá chưa xong. Thử đọc lại.'; if (document.getElementById('bgmCho')) scrDonBaoGia(); }
}

function bgmGui() {
  var d = BGM.d;
  return { ncc: d.ncc, ngay_can: d.ngay_can, thue: d.thue, gom: d.gom, so: d.so, tong_doc: d.tong_doc, tong_xem: d.tong_xem,
    tep: BGM.san ? [] : BGM.tep.map(function (t) { return { url: t.url, loai: 'bao-gia' }; }),
    mon: d.mon.map(function (m) { return { viet: m.viet, ma: m.ma, dvt: m.dvt, sl: m.sl, gia: m.gia, thue: m.thue, bh: m.bh || 0 }; }) };
}
var bgmLuotTien = 0, bgmHenTien = 0;
/* Hỏi máy chủ tổng mới sau khi sửa. Trả lời muộn của lượt cũ thì bỏ. */
function bgmTinh(ngay) {
  clearTimeout(bgmHenTien);
  var luot = ++bgmLuotTien;
  if (BGM && BGM.d) { BGM.d.tong_xem = null; BGM.tien = null; }
  bgmVeTien();
  bgmHenTien = setTimeout(async function () {
    var r;
    try { r = await api('vagabond.bao_gia_mua.xem_thu', { du_lieu: JSON.stringify(bgmGui()) }); } catch (e) { r = { loi: errMsg(e) }; }
    if (luot !== bgmLuotTien || !BGM || !BGM.d) return;
    BGM.tien = r; BGM.d.tong_xem = r.loi ? null : r.tong;
    bgmVeTien();
  }, ngay ? 0 : 600);
}
function bgmTienHtml() {
  var r = BGM.tien;
  if (!r) return '<div style="font-size:14px;color:#6b7280;padding:10px 0">Đang tính...</div>';
  if (r.loi) return '<div style="font-size:14px;line-height:1.5;color:#8a5b00;padding:10px 0">Chưa tính được tổng. ' + h(r.loi) + '</div>';
  return bgmDong('Tiền hàng', money(r.tien_hang) + ' đ') + bgmDongThue(r.thue) + bgmDong('Tổng cộng', money(r.tong) + ' đ', 'font-weight:800;color:#111827;font-size:16px;') +
    (r.doi_10 ? '<div style="font-size:13.5px;line-height:1.5;color:#4b5563;margin-top:4px">Cần hàng ngày ' + dmy(r.ngay_can) + ', sau hạn giảm thuế 8%, nên đơn tính 10%.</div>' : '');
}
function bgmSoHtml() {
  var r = BGM.tien, d = BGM.d, o = function (nen, mau, chu) { return '<div style="margin-top:10px;padding:10px 12px;border-radius:10px;background:' + nen + ';color:' + mau + ';font-size:14px;line-height:1.5">' + chu + '</div>'; };
  if (!r) return '';
  if (r.loi) return o('#fff6e5', '#8a5b00', 'Còn chỗ chưa xong: ' + h(r.loi));
  if (r.so.khop === null) return o('#f2f7f8', '#33505a', 'Tổng ' + money(r.tong) + ' đ. Báo giá không ghi tổng để so.');
  return r.so.khop ? o('#ecfdf5', '#065f46', '✓ Tổng ' + money(r.tong) + ' đ, ' + (Math.abs(r.so.lech) > 1 ? 'lệch ' + money(Math.abs(r.so.lech)) + ' đ so với giá đã duyệt vì đơn giá làm tròn.' : BGM.san ? 'khớp giá đã duyệt.' : 'khớp số ghi trên báo giá.'))
    : o('#fff6e5', '#8a5b00', 'Tổng ' + money(r.tong) + ' đ, ' + (r.so.lech > 0 ? 'nhiều' : 'ít') + ' hơn báo giá ' + money(Math.abs(r.so.lech)) + ' đ (báo giá ghi ' + money(d.tong_doc) + ' đ). Kiểm lại thuế, số lượng, phí và giảm giá.');
}
function bgmVeTien() {
  var a = document.getElementById('bgmTien'), b = document.getElementById('bgmSo'), n = document.getElementById('bgmLuu');
  if (a) a.innerHTML = bgmTienHtml();
  if (b) b.innerHTML = bgmSoHtml();
  [n, document.getElementById('bgmXong')].forEach(function (x) { if (x) x.disabled = !(BGM && BGM.tien && !BGM.tien.loi); });
}
/* v1294 (anh Việt chọn 31/12/2026 "Máy soạn cả mã và thiết bị"): dòng chưa có mã thì hệ thống soạn sẵn
   mã, Thu mua bấm đồng ý mới mở. Máy chủ: vagabond/soan_ma.py. m.soan là bản nháp, có mã rồi thì thôi. */
/* Theo đơn giá đang gõ, không theo giá lúc đọc báo giá (Codex #1336). Máy chủ kiểm lại lúc tạo. */
function bgmTaiSan(m) { return !!(m.soan && m.soan.tai_san_tu && Number(m.gia) >= m.soan.tai_san_tu); }
function bgmSoanHtml(m, i) {
  var s = m.soan;
  if (m.ma || !s) return '';
  var dau = '<div style="margin-top:10px;padding:11px 12px;border-radius:12px;background:#fff;border:1px solid #d5dae1;font-size:14px;line-height:1.5">';
  if (bgmTaiSan(m)) return dau + '<b>Món từ 30 triệu là tài sản cố định.</b><br>Nhờ Kế toán mở mã, rồi bấm Chọn mã.</div>';
  var phu = [s.quy_cach ? 'Quy cách: ' + h(s.quy_cach) : '', s.thuong_hieu ? 'Hãng: ' + h(s.thuong_hieu) : '', h(s.loai) + ', tính theo ' + h(String(s.dvt).toLowerCase())].filter(Boolean);
  return dau + '<div style="font-size:13px;color:#4b5563">Mã mới soạn sẵn</div><b style="font-size:15px;overflow-wrap:anywhere">' + h(s.ten) + '</b>' +
    '<div style="color:#4b5563;font-size:13.5px;overflow-wrap:anywhere">' + phu.join('<br>') + '</div>' +
    (s.loi ? '<div style="color:#92400e;font-size:13.5px;margin-top:6px">' + h(s.loi) + '</div>' : '') +
    '<div style="display:flex;gap:10px;margin-top:10px"><button type="button" class="btn gh" data-bgmsoansua="' + i + '" style="flex:1;margin:0;min-height:46px;padding:0 10px;font-size:15px">Sửa</button>' +
    (s.loi ? '' : '<button type="button" class="btn" data-bgmsoantao="' + i + '" style="flex:2;margin:0;min-height:46px;padding:0 10px;font-size:15px">Tạo mã này</button>') + '</div></div>';
}
/* Mở mã từ bản nháp s. Trả câu lỗi để hộp Sửa còn giữ chữ đang gõ; xong thì gắn mã vào dòng. */
async function bgmSoanTao(m, s) {
  var ly = '';
  if (s.can_ly_do) {
    ly = await hoiChon('Đã có mã gần giống', 'Chỉ khác hãng hoặc model thì bấm Thôi rồi chọn mã cũ ở phần "Có phải là". Cần mã riêng thì chọn lý do.',
      s.ly_do_ds.map(function (x) { return { k: x[0], nhan: x[0], mo_ta: x[1] }; }), null);
    if (!ly) return null;
  }
  var bgm = BGM, r;
  busy(1);
  try { r = await api('vagabond.soan_ma.tao', { du_lieu: JSON.stringify(Object.assign({}, s, { ly_do: ly, ly_do_ds: undefined })), dvt_viet: m.dvt_viet || '', gia: m.gia || 0 }); }
  catch (e) { return errMsg(e); } finally { busy(0); }
  Object.assign(m, r, { soan: null });
  toast((r.da_co ? 'Mã này đã có: ' : 'Đã tạo mã ') + r.ma, 4000);
  if (BGM === bgm && S.stack[S.stack.length - 1] === scrDonBaoGia) { bgmTinh(1); scrDonBaoGia(); }
  return '';
}
function bgmSoanSua(m) {
  var s = Object.assign({}, m.soan), o = [['ten', 'Tên mã', 'Chỉ ghi tên hàng, không ghi hãng, model'], ['quy_cach', 'Quy cách', 'Model, công suất, cách đóng gói'], ['thuong_hieu', 'Hãng', 'Nhiều hãng thì cách nhau bằng dấu chấm phẩy']];
  var k = hopKhung('Sửa mã mới', '<div style="font-size:13.5px;line-height:1.5;color:#4b5563;overflow-wrap:anywhere">Trên báo giá: ' + h(m.viet) + '</div>' + o.map(function (x) {
    return '<label style="display:block;font-size:13px;font-weight:700;color:#374151;margin-top:12px">' + x[1] + '<input type="text" class="nt" maxlength="' + (x[0] === 'ten' ? 100 : x[0] === 'quy_cach' ? 140 : 60) + '" data-soan="' + x[0] + '" placeholder="' + x[2] + '" value="' + h(s[x[0]]) + '" style="height:48px;margin-top:5px"></label>';
  }).join('') + '<div data-soanloi role="alert" style="font-size:14px;line-height:1.5;color:#a1201a;margin-top:10px">' + h(s.loi || '') + '</div>',
    '<button type="button" class="btn gh" data-soanthoi style="flex:1;margin:0">Thôi</button><button type="button" class="btn" data-soantao style="flex:2;margin:0">Tạo mã này</button>');
  k.box.onclick = async function (e) {
    if (e.target.closest('.x,[data-soanthoi]')) return k.dong();
    if (!e.target.closest('[data-soantao]')) return;
    k.box.querySelectorAll('[data-soan]').forEach(function (n) { s[n.getAttribute('data-soan')] = n.value.trim(); });
    var loi = await bgmSoanTao(m, s);
    if (loi === '') return k.dong();
    if (loi) k.box.querySelector('[data-soanloi]').textContent = String(loi).replace(/<[^>]+>/g, ' ');
  };
}
/* Đơn chỉ gồm hàng in để tặng (in_tang.py): ghi thẳng chi phí, không có phiếu nhập kho. */
function bgmLaTang(mon) { var t = ((BGM || {}).soan || {}).tang; return !!t && mon.every(function (m) { return m.ma === t; }); }
function bgmMonHtml(m, i, tao, tang) {
  var nhac = (m.nhac || []).concat(m.ma && m.nhac_dvt ? [m.nhac_dvt] : []), vang = !m.ma || nhac.length;
  return '<div class="card" style="padding:13px 14px;' + (vang ? 'border:1.5px solid #f5c451;background:#fffbeb' : '') + '">' +
    '<div style="display:flex;gap:10px;align-items:flex-start"><div style="flex:1;min-width:0"><b style="font-size:15px">' + h(m.ma ? m.ten : 'Chưa có mã hàng') + '</b>' +
    '<div style="font-size:13.5px;color:#4b5563;line-height:1.45;margin-top:2px;overflow-wrap:anywhere">Trên báo giá: ' + h(m.viet) + '</div></div>' +
    '<button type="button" class="btn gh" data-bgmma="' + i + '" style="width:auto;margin:0;min-height:44px;padding:0 14px;font-size:14px;flex:none">' + (m.ma ? 'Đổi mã' : 'Chọn mã') + '</button></div>' +
    (!m.ma && (m.chon || []).length ? '<div style="font-size:13.5px;color:#4b5563;margin-top:9px">Có phải là</div><div class="chips" style="flex-wrap:wrap;overflow:visible;padding:4px 0 0">' +
      m.chon.map(function (c) { return '<button type="button" class="chip" data-bgmgy="' + i + '|' + h(c.ma) + '" style="min-height:44px;white-space:normal;text-align:left">' + h(c.ten) + '</button>'; }).join('') + '</div>' : '') + '<div data-bgmsoan="' + i + '">' + bgmSoanHtml(m, i) + '</div>' +
    (!m.ma && tao ? '<button type="button" class="btn gh" data-bgmmoma="' + i + '" style="margin:9px 0 0;min-height:44px;font-size:14px">Chưa có mã, tạo mã mới</button>' : '') +
    (tang && !m.ma ? '<button type="button" class="btn gh" data-bgmtang="' + i + '" style="margin:9px 0 0;min-height:44px;font-size:14px">Đồ tặng kèm hộp bánh, không nhập kho</button>' : '') +
    (tang && m.ma === tang ? '<div style="font-size:14px;line-height:1.5;color:#33505a;background:#f2f7f8;border:1px solid #cfe1e6;border-radius:9px;padding:9px 11px;margin-top:9px">Ghi thẳng chi phí, Kho không phải nhập kho. Hàng cần giữ tồn kho thì bấm Đổi mã.</div>' : '') +
    '<div style="display:flex;gap:10px;margin-top:10px"><label style="flex:1;min-width:0;font-size:13px;color:#4b5563">Số lượng' + (m.dvt ? ' (' + h(m.dvt.toLowerCase()) + ')' : '') +
    '<input type="text" inputmode="decimal" data-sl="1" data-bgmsl="' + i + '" value="' + h(slChuoi(m.sl || '')) + '" style="' + BGM_O + '"></label>' +
    '<label style="flex:1;min-width:0;font-size:13px;color:#4b5563">Đơn giá (đ)<input type="text" inputmode="decimal" data-sl="1" data-bgmgia="' + i + '" value="' + h(slChuoi(m.gia)) + '" style="' + BGM_O + '"></label></div>' +
    (m.tb || m.bh ? '<label style="display:block;font-size:13px;color:#4b5563;margin-top:10px">Bảo hành (tháng)' +
      '<input type="text" inputmode="numeric" data-oso="tien" data-bgmbh="' + i + '" maxlength="3" placeholder="Báo giá không ghi" value="' + h(m.bh || '') + '" style="' + BGM_O + '"></label>' : '') +
    ((m.dvts || []).length > 1 ? '<div class="chips" style="flex-wrap:wrap;overflow:visible;padding:9px 0 0">' + m.dvts.map(function (u) { return bgmChip('bgmdvt', i + '|' + u, u, u === m.dvt); }).join('') + '</div>' : '') +
    (nhac.length ? '<div style="font-size:13.5px;color:#92400e;line-height:1.5;margin-top:9px">' + nhac.map(h).join('<br>') + '</div>' : '') +
    '<button type="button" data-bgmbo="' + i + '" style="border:0;background:none;padding:0;margin:4px 0 -6px;min-height:44px;font:inherit;font-size:13.5px;font-weight:700;color:#b3261e;cursor:pointer">Bỏ dòng này</button></div>';
}

/* Màn con của scrDonMua: kiểm bản đơn mua hệ thống soạn từ báo giá rồi lưu nháp. */
async function scrDonBaoGia() {
  if (!BGM) return go(scrDonMua, true);
  var tenTep = BGM.tep.map(function (t) { return h(t.ten); }).join(', ');
  if (BGM.tt !== 'xong' || !BGM.d) {
    var dang = BGM.tt === 'dang';
    var b0 = frame('Soạn đơn từ báo giá', '<div class="card"' + (dang ? ' id="bgmCho"' : '') + ' style="padding:22px 16px;text-align:center"><div style="font-size:30px">' + (dang ? '⏳' : '⚠️') + '</div>' +
      '<b style="font-size:16px;display:block;margin-top:8px">' + (dang ? 'Đang đọc báo giá...' : 'Chưa đọc được báo giá') + '</b>' +
      '<div style="font-size:14px;line-height:1.55;color:#4b5563;margin-top:6px;overflow-wrap:anywhere">' + (dang ? tenTep + '<br>Thường mất dưới một phút. Đọc xong màn này tự hiện bản soạn.' : h(BGM.loi)) + '</div></div>' +
      (dang ? '' : '<button type="button" class="btn" data-bgmlai>Đọc lại tệp này</button><button type="button" class="btn gh" data-bgmkhac style="margin-top:10px">Chọn tệp khác</button>'));
    b0.onclick = function (e) {
      if (e.target.closest('[data-bgmlai]')) return bgmDoc(BGM.tep, BGM.brief, BGM.soan);
      if (e.target.closest('[data-bgmkhac]')) { BGM = null; return go(scrDonMua, true); }
    };
    if (dang) bgmCho(BGM.ma);
    return;
  }
  var d = BGM.d, sec = function (x) { return '<div class="sec" style="margin-top:14px">' + x + '</div>'; };
  var coThue = { get chon() { return d.thue; }, set chon(v) { d.thue = v; d.thue_ly_do = ''; d.thue_chac = 1; }, get gom() { return d.gom; }, set gom(v) { d.gom = v; }, mon: d.mon };
  var html = '<div class="card" style="padding:14px"><div style="font-size:16px;font-weight:700">' + (BGM.brief ? 'Kiểm lại rồi xác nhận' : 'Kiểm lại rồi lưu nháp') + '</div>' +
    '<div style="font-size:14px;color:#4b5563;line-height:1.5;margin-top:4px;overflow-wrap:anywhere">' + (BGM.san ? 'Soạn sẵn từ giá đã duyệt của <b>' + h(BGM.soan.ten) + '</b>' : 'Đọc từ <b>' + tenTep + '</b>') + (d.so ? ' · số ' + h(d.so) : '') + '</div><div id="bgmSo">' + bgmSoHtml() + '</div>' +
    ((d.khac || []).length ? '<details style="margin-top:10px;font-size:14px;line-height:1.5;color:#92400e"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer">Báo giá còn ghi ' + d.khac.length + ' khoản chưa đưa vào đơn ▾</summary>' + d.khac.map(h).join('<br>') + '</details>' : '') +
    (d.qua_nhieu ? '<div style="margin-top:10px;font-size:14px;color:#92400e">Báo giá quá dài, mới lấy 60 dòng đầu.</div>' : '') + '</div>' +
    sec('Nhà cung cấp') + '<div class="card" style="padding:12px 14px;' + (d.ncc ? '' : 'border:1.5px solid #f5c451;background:#fffbeb') + '"><div style="display:flex;align-items:center;gap:10px"><div style="flex:1;min-width:0"><b style="font-size:15px">' + h(d.ncc ? d.ten_ncc : 'Chưa chọn nhà cung cấp') + '</b>' +
    '<div style="font-size:13.5px;color:#4b5563;line-height:1.45">Trên báo giá: ' + h(d.ncc_viet || 'không ghi tên') + (d.mst_viet ? ' · MST ' + h(d.mst_viet) : '') + '</div></div>' +
    '<button type="button" class="btn gh" data-bgmncc style="width:auto;margin:0;min-height:44px;padding:0 16px;flex:none">' + (d.ncc ? 'Đổi' : 'Chọn') + '</button></div>' +
    (!d.ncc && (d.ncc_chon || []).length ? '<div class="chips" style="flex-wrap:wrap;overflow:visible;padding:9px 0 0">' + d.ncc_chon.map(function (c) { return '<button type="button" class="chip" data-bgmnccgy="' + h(c.ncc) + '" style="min-height:44px;white-space:normal;text-align:left">' + h(c.ten) + '</button>'; }).join('') + '</div>' : '') + '</div>' +
    sec('Ngày cần hàng') + '<div class="card" style="padding:12px 14px;display:flex;flex-direction:row;align-items:center;gap:10px;' + (d.ngay_can ? '' : 'border:1.5px solid #f5c451;background:#fffbeb') + '"><div style="flex:1;font-size:15px;font-weight:700">' + (d.ngay_can ? dmy(d.ngay_can) : 'Chưa chọn ngày') + '</div>' +
    '<button type="button" class="btn gh" data-bgmngay style="width:auto;margin:0;min-height:44px;padding:0 16px">' + (d.ngay_can ? 'Đổi' : 'Chọn') + '</button></div>' +
    sec('Mặt hàng') + d.mon.map(function (m, i) { return bgmMonHtml(m, i, (BGM.soan || {}).tao_ma, (BGM.soan || {}).tang); }).join('') +
    (BGM.brief ? '<div style="display:flex;gap:10px;margin:0 0 4px"><button type="button" class="btn gh" data-bgmthemmon style="flex:1;margin:0;min-height:48px;padding:0 8px;font-size:14px">＋ Thêm mặt hàng</button>' +
      (BGM.san && BGM.soan.doc_duoc ? '<button type="button" class="btn gh" data-bgmdocdong style="flex:1;margin:0;min-height:48px;padding:0 8px;font-size:14px">Đọc từng dòng báo giá</button>' : '') + '</div>' : '') +
    sec('Thuế suất') + '<div class="card" style="padding:14px;' + (d.thue === BGM_CHUA ? 'border:1.5px solid #f5c451;background:#fffbeb' : '') + '">' + bgmKhoiThue(coThue) +
    (d.thue_ly_do ? '<div style="font-size:13.5px;color:' + (d.thue_chac ? '#4b5563' : '#92400e') + ';line-height:1.5;margin-top:10px">' + h(d.thue_ly_do) + '</div>' : '') +
    '<div id="bgmTien" style="margin-top:10px;border-top:1px solid #f0f2f6;padding-top:6px">' + bgmTienHtml() + '</div></div>' +
    '<div class="card" style="padding:12px 14px;font-size:14px;line-height:1.5;color:#374151">' + (BGM.brief ? (BGM.tep.length ? 'Tờ báo giá tự nằm trong hồ sơ của đơn. ' : '') + 'Xác nhận xong thì không sửa số lượng, giá, thuế trên app được nữa. ' + (bgmLaTang(d.mon) ? 'Hàng để tặng nên không có phiếu nhập kho. ' : 'Kho thấy đơn để nhận hàng. ') + 'Hệ thống không tự gửi thư cho nhà in.' : 'Lưu xong, tệp báo giá nằm luôn trong đơn. Đơn chỉ có hiệu lực khi Thu mua bấm Xác nhận.') + '</div>';
  var tat = BGM.tien && !BGM.tien.loi ? '' : ' disabled';
  var b = frame('Soạn đơn từ báo giá', html, { footer: BGM.brief ? '<div class="brf-f"><button type="button" class="btn gh" id="bgmLuu" style="margin:0"' + tat + '>Lưu nháp</button><button type="button" class="btn" id="bgmXong" style="margin:0"' + tat + '>Xác nhận đơn mua</button></div>'
    : '<button type="button" class="btn" id="bgmLuu" style="margin:0"' + tat + '>Lưu nháp đơn mua ' + d.mon.length + ' món</button>' });
  b.oninput = function (e) {
    var o = e.target, sl = o.hasAttribute('data-bgmsl'), i = Number(o.getAttribute(sl ? 'data-bgmsl' : 'data-bgmgia'));
    if (o.hasAttribute('data-bgmbh')) { d.mon[Number(o.getAttribute('data-bgmbh'))].bh = Number(o.value) || 0; return; }
    if (!sl && !o.hasAttribute('data-bgmgia')) return;
    var v = slDoc(o.value), ts = bgmTaiSan(d.mon[i]);
    d.mon[i][sl ? 'sl' : 'gia'] = v == null || isNaN(v) ? null : v;
    if (ts !== bgmTaiSan(d.mon[i])) b.querySelector('[data-bgmsoan="' + i + '"]').innerHTML = bgmSoanHtml(d.mon[i], i);
    bgmTinh();
  };
  b.onclick = async function (e) {
    var t = function (k) { return e.target.closest('[data-' + k + ']'); }, n, p;
    if (bgmBamThue(e, coThue)) { bgmTinh(1); return scrDonBaoGia(); }
    if (t('bgmncc')) { n = await gmChonNcc(); if (n) { d.ncc = n.ncc; d.ten_ncc = n.ten; bgmTinh(1); scrDonBaoGia(); } return; }
    if ((n = t('bgmnccgy'))) { p = d.ncc_chon.filter(function (x) { return x.ncc === n.getAttribute('data-bgmnccgy'); })[0]; d.ncc = p.ncc; d.ten_ncc = p.ten; bgmTinh(1); return scrDonBaoGia(); }
    if (t('bgmngay')) { n = await hoiNgay(d.ngay_can || addDays(today(), 7), 'Cần hàng ngày nào?'); if (n) { d.ngay_can = n; bgmTinh(1); scrDonBaoGia(); } return; }
    if (t('bgmthemmon')) return bgmThemMon();
    if (t('bgmdocdong')) {
      var ma = BGM.brief, so = BGM.soan;
      busy(1);
      try { n = await api('vagabond.dat_in.tep_soan_don', { ma: ma, nguon: so.nguon }); } catch (er) { return baoTin(errMsg(er)); } finally { busy(0); }
      return bgmDoc(n.tep, ma, so);
    }
    if ((n = t('bgmtang'))) return bgmDatMa(d.mon[Number(n.getAttribute('data-bgmtang'))], BGM.soan.tang);
    if ((n = t('bgmmoma'))) return bgmMoMa(d.mon[Number(n.getAttribute('data-bgmmoma'))]);
    if ((n = t('bgmsoansua'))) return bgmSoanSua(d.mon[Number(n.getAttribute('data-bgmsoansua'))]);
    if ((n = t('bgmsoantao'))) { p = d.mon[Number(n.getAttribute('data-bgmsoantao'))]; n = await bgmSoanTao(p, p.soan); if (n) baoTin(n); return; }
    if ((n = t('bgmma'))) return bgmChonMa(d.mon[Number(n.getAttribute('data-bgmma'))]);
    if ((n = t('bgmgy'))) { p = n.getAttribute('data-bgmgy').split('|'); return bgmDatMa(d.mon[Number(p[0])], p.slice(1).join('|')); }
    if ((n = t('bgmdvt'))) { p = n.getAttribute('data-bgmdvt').split('|'); d.mon[Number(p[0])].dvt = p.slice(1).join('|'); d.mon[Number(p[0])].nhac_dvt = ''; bgmTinh(1); return scrDonBaoGia(); }
    if ((n = t('bgmbo'))) {
      p = Number(n.getAttribute('data-bgmbo'));
      if (d.mon.length < 2) return toast('Đơn phải còn ít nhất một món', 4000);
      if (await hoiCo('Bỏ dòng này?', d.mon[p].viet + '\nDòng này sẽ không nằm trong đơn mua.', 'Bỏ dòng', 1)) { d.mon.splice(p, 1); bgmTinh(1); scrDonBaoGia(); }
    }
  };
  document.getElementById('bgmLuu').onclick = function () { bgmLuuDon(); };
  if (BGM.brief) document.getElementById('bgmXong').onclick = function () { bgmLuuDon(1); };
  if (!BGM.tien) bgmTinh(1);
}
async function bgmChonMa(m) {
  var r;
  busy(1);
  try { r = await api('vagabond.bao_gia_mua.tim_mon', { in_an: BGM && BGM.brief ? 1 : 0 }); } catch (e) { return toast(errMsg(e), 6000); } finally { busy(0); }
  sheet('Chọn mã cho ' + m.viet, r.ds.map(function (x) { return { value: x.ma, label: x.ten, phu: x.dvt, tim: x.ma }; }), m.ma, function (x) { bgmDatMa(m, x.value); }, 'tim');
}
async function bgmDatMa(m, ma) {
  busy(1);
  try { Object.assign(m, await api('vagabond.bao_gia_mua.mon_da_chon', { ma: ma, dvt_viet: m.dvt_viet || '' })); }
  catch (e) { return toast(errMsg(e), 6000); } finally { busy(0); }
  bgmTinh(1); scrDonBaoGia();
}
/* xn: việc in đã duyệt giá thì lưu và xác nhận trong một lần bấm. Xác nhận hỏng hay quay lại giữa chừng thì đơn còn là bản nháp, mở sẵn. */
async function bgmLuuDon(xn) {
  var d = BGM.d, nho = [];
  if (d.thue === BGM_CHUA) nho.push('chưa chọn thuế suất');
  if (d.thue === BGM_NHIEU && d.mon.some(function (m) { return !m.thue; })) nho.push('có món chưa chọn thuế suất, đang tính 0 đ');
  if (BGM.tien && BGM.tien.so && BGM.tien.so.khop === 0) nho.push('tổng chưa khớp số ghi trên báo giá');
  if (nho.length && !await hoiCo(xn ? 'Vẫn xác nhận?' : 'Vẫn lưu nháp?', 'Đơn còn: ' + nho.join('; ') + '.\n' + (xn ? 'Xác nhận xong thì không sửa trên app được nữa.' : 'Lưu nháp được, sửa tiếp trong đơn trước khi xác nhận.'), xn ? 'Xác nhận' : 'Lưu nháp')) return;
  var r;
  busy(1);
  try {
    r = await api('vagabond.bao_gia_mua.luu', { du_lieu: JSON.stringify(bgmGui()), brief: BGM.brief || '', nguon: (BGM.soan || {}).nguon || '' });
    BGM = null; poXem = r.don;
    if (r.da_co || !xn) toast(r.da_co ? 'Báo giá này đã có đơn ' + r.don : 'Đã lưu nháp đơn ' + r.don, 5000);
    go(scrDonMuaXem, true);
  } catch (e) { r = null; toast(errMsg(e), 8000); }
  finally { busy(0); }
  if (r && xn && !r.da_co) await bgmXacNhan({ name: r.don }, 1);
}

/* Khối Hồ sơ của đơn hàng trong chi tiết đơn (anh Việt đặt tên 25/12/2026). Nút đứng trước danh sách,
   danh sách hiện BGM_HS tệp đầu rồi mới tới nút mở phần còn lại (AGENTS.md bep mục 17). */
var BGM_HS = 3;
function bgmDongTep(f) {
  return '<a href="' + h(f.url) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;gap:10px;min-height:48px;padding:9px 0;border-top:1px solid #f0f2f6;color:inherit;text-decoration:none">' +
    '<span style="font-size:20px">📄</span><span style="flex:1;min-width:0"><b style="font-size:14.5px">' + h(f.ten_loai) + '</b><span style="display:block;font-size:13px;line-height:1.45;color:#4b5563;overflow-wrap:anywhere">' + h(f.ten) +
    (f.goc && f.goc !== f.ten ? '<br><span style="color:#6b7280">Tên gốc: ' + h(f.goc) + '</span>' : '') + '</span></span><span style="color:#0B7C93;font-weight:700;font-size:14px">Mở</span></a>';
}
function bgmHoSo(d) {
  var ds = d.ho_so || [], nut = 'flex:1;margin:0;min-height:48px;padding:0 10px;font-size:15px';
  return '<div class="sec">Hồ sơ của đơn hàng' + (ds.length ? ' · ' + ds.length + ' tệp' : '') + '</div><div class="card" style="padding:14px">' +
    '<div style="display:flex;gap:10px;margin-bottom:10px">' + (d.docstatus !== 2 ? '<button type="button" class="btn gh" data-bgmthem style="' + nut + '">Thêm hồ sơ</button>' : '') +
    (ds.length ? '<a class="btn gh" href="/api/method/vagabond.bao_gia_mua.tai_bo?name=' + encodeURIComponent(d.name) + '" style="' + nut + ';display:flex;align-items:center;justify-content:center;box-sizing:border-box;text-decoration:none">Tải cả bộ</a>' : '') + '</div>' +
    (ds.length ? ds.slice(0, BGM_HS).map(bgmDongTep).join('') +
      (ds.length > BGM_HS ? '<div id="bgmHsThem"><button type="button" class="btn gh" data-bgmhsthem style="margin:8px 0 0;min-height:44px;font-size:14px">Xem thêm ' + (ds.length - BGM_HS) + ' tệp ▾</button></div>' : '')
      : '<div style="font-size:14px;line-height:1.5;color:#6b7280">Chưa có tệp nào. Báo giá, hợp đồng, mẫu đã duyệt để ở đây cho dễ tìm.</div>') +
    '<div style="font-size:13.5px;line-height:1.5;color:#4b5563;margin-top:10px">Các tệp này tự đi theo Hồ sơ thanh toán của đơn.</div></div>';
}
function bgmThemHoSo(d) {
  var loai = 'bao-gia';
  TDK.hosodon = null;
  var tuy = { nhan: '📎 Chọn tệp', goi_y: 'Ảnh hoặc PDF. Hệ thống tự đặt tên theo mã đơn, loại giấy, nhà cung cấp.' };
  var chips = function () { return BGM_GIAY.map(function (x) { return bgmChip('bgmgiay', x[0], x[1], loai === x[0]); }).join(''); };
  var k = hopKhung('Thêm hồ sơ của đơn', '<div style="font-size:14px;color:#4b5563;margin-bottom:8px">Đây là giấy gì?</div><div class="chips" id="bgmGiay" style="flex-wrap:wrap;overflow:visible;padding:0">' + chips() + '</div>' + tdkKhoi('hosodon', tuy),
    '<button type="button" class="btn" data-bgmluuhs style="flex:1;margin:0">Lưu vào đơn</button>');
  tdkNoi(k.box, 'hosodon', tuy);
  k.box.addEventListener('click', async function (e) {
    if (e.target.closest('.x')) return k.dong();
    var n = e.target.closest('[data-bgmgiay]');
    if (n) { loai = n.getAttribute('data-bgmgiay'); k.box.querySelector('#bgmGiay').innerHTML = chips(); return; }
    if (!e.target.closest('[data-bgmluuhs]')) return;
    var ds = tdkDs('hosodon');
    if (!ds.length) return toast('Chưa chọn tệp nào', 4000);
    busy(1);
    try { await api('vagabond.bao_gia_mua.them_ho_so', { name: d.name, urls: JSON.stringify(ds), loai: loai }); k.dong(); toast('Đã lưu ' + ds.length + ' tệp vào đơn', 4000); go(scrDonMuaXem, true); }
    catch (er) { toast(errMsg(er), 7000); }
    finally { busy(0); }
  });
}
function bgmDoiThue(d) {
  var t = { chon: d.thue_dong.chon, gom: d.thue_dong.gom, mon: d.mon.map(function (m) { return { ten: m.ten, dong: m.dong, thue: m.thue }; }) };
  var k = hopKhung('Thuế suất của đơn', '<div id="bgmDoi">' + bgmKhoiThue(t) + '</div>', '<button type="button" class="btn" data-bgmluuthue style="flex:1;margin:0">Lưu thuế suất</button>');
  /* Đơn nhiều món thì danh sách mức dài: nút Lưu luôn nằm ở đáy hộp. */
  k.box.querySelector('[data-bgmluuthue]').parentNode.style.cssText += ';position:sticky;bottom:0;background:#fff;padding:10px 0';
  k.box.addEventListener('click', async function (e) {
    if (e.target.closest('.x')) return k.dong();
    if (bgmBamThue(e, t)) { k.box.querySelector('#bgmDoi').innerHTML = bgmKhoiThue(t); return; }
    if (!e.target.closest('[data-bgmluuthue]')) return;
    if (!t.chon) return toast('Chọn một mức thuế suất', 4000);
    var dong = {};
    t.mon.forEach(function (m) { dong[m.dong] = m.thue || ''; });
    busy(1);
    try { await api('vagabond.bao_gia_mua.doi_thue', { name: d.name, chon: t.chon, gom: t.gom ? 1 : 0, dong: JSON.stringify(dong) }); k.dong(); go(scrDonMuaXem, true); }
    catch (er) { toast(errMsg(er), 7000); }
    finally { busy(0); }
  });
}
/* Màn con của scrGomMua và scrDonMuaXem: món nào đặt nhiều hơn số hệ thống tính thì hỏi lý do
   trước khi đặt (nen_dat.py). Chỉ nhắc: chọn lý do là đặt được. Trả '' khi không có gì phải hỏi, chuỗi lý do,
   hoặc null khi người đặt quay lại sửa số. Đọc số hỏng thì coi như không có gì phải hỏi. */
function ndtCau(ds) {
  return ds.slice(0, 3).map(function (x) {
    return '<div style="margin-bottom:8px"><b>' + h(x.ten) + '</b><br>Đang đặt <b>' + kl(x.dat, x.dvt) + '</b>, ' + (x.nen > 0 ? 'nên đặt <b>' + kl(x.nen, x.dvt) + '</b>' : '<b>chưa cần mua thêm</b>') + '. ' + h(x.giai) + '</div>';
  }).join('') + (ds.length > 3 ? '<div>và ' + (ds.length - 3) + ' món nữa</div>' : '');
}
async function ndtHoi(gui) {
  var r;
  busy(1);
  try { r = await api('vagabond.nen_dat.xem', gui); } catch (e) { return ''; } finally { busy(0); }
  if (!r || !(r.vuot || []).length) return '';
  var k = await hoiChon('Đặt nhiều hơn số cần', ndtCau(r.vuot) + '<b>Vẫn đặt thì chọn lý do:</b>', r.ly_do.map(function (x) { return { k: x.k, nhan: x.k, mo_ta: x.mo_ta }; }));
  if (k !== 'Khác') return k;
  var ghi = await hoiChu('Lý do đặt thêm', 'Lưu trên đơn mua để tra lại.', '', { goi_y: 'Ví dụ: khách đặt thêm 50 hộp', bat_buoc: 1, nut: 'Tiếp tục đặt' });
  return ghi || null;
}

/* gon: màn soạn đơn đã hiện đủ số và lời nhắc nên không hỏi lại lần nữa. */
async function bgmXacNhan(d, gon) {
  var ly = await ndtHoi({ don: d.name });
  if (ly === null) return;
  if (!gon && !await hoiCo('Xác nhận đơn ' + d.name + '?', (d.ten_ncc || d.ncc) + ', ' + d.mon.length + ' món, tổng ' + money(d.tong) + ' đ' +
    (d.thue_dong.thieu ? '\nĐơn chưa chọn đủ thuế suất, thuế đang tính ' + money(d.thue_dong.tien) + ' đ.' : '') +
    '\nXác nhận xong thì không sửa số lượng, giá, thuế trên app được nữa. ' + (d.khong_kho ? 'Hàng để tặng nên không có phiếu nhập kho. ' : 'Kho thấy đơn để nhận hàng. ') + 'Hệ thống không tự gửi thư cho nhà cung cấp.', 'Xác nhận đơn')) return;
  busy(1);
  try { await api('vagabond.bao_gia_mua.xac_nhan', { name: d.name, ly_do_vuot: ly }); toast('Đã xác nhận đơn ' + d.name, 5000); go(scrDonMuaXem, true); }
  catch (e) { toast(errMsg(e), 8000); }
  finally { busy(0); }
}

/* ---------------- Tao nha cung cap (anh Viet giao 21/08/2026)

   Uyen vap hai chuyen khi thu tao NCC tren app: khong co quyen Tao, va form
   chung cua khung danh muc chi co bon o. Bon o do du de sinh mot cai ten
   trong danh sach, nhung thieu dung nhung thu lam viec duoc: email de gui
   don mua hang, so tai khoan de lap ho so thanh toan, dia chi de len hoa
   don.

   Man nay xep theo dung thu tu tay nguoi lam: go MA SO THUE truoc, may tra
   cuu va dien ho ten voi dia chi, roi moi toi lien he va tai khoan. Tra
   cuu chi DIEN VAO O; nguoi dung van nhin thay va sua duoc truoc khi Luu.

   Tien to ncc = nha cung cap. Da kiem va cham ten truoc khi dat (QT-28). */

var nccF = null, nccDm = null;
/* Man tao nha cung cap duoc goi tu NHIEU cho: man Mua hang, va cac man lap
   ho so thanh toan khi go mai khong ra ten. `nccXongThi` la cho de man goi
   cai lai mot viec phai lam sau khi luu xong - thuong la quay ve dung man
   cu voi nha cung cap vua tao da duoc chon san.
   Anh Viet 21/08/2026: chi Dung lap phieu dong BHXH ma khong tim ra ben
   BHXH, vi ca tiem chua co ho so nha cung cap nao ten nhu vay va man do
   khong co duong tao moi. */
var nccXongThi = null;

function nccTaoNhanh(goiY, xong) {
  /* Mo man tao nha cung cap, dien san cai ten nguoi ta vua go tim.
     Go "bao hiem xa hoi" khong ra gi ma bam tao moi thi o Ten phai co san
     chu do, khong bat go lai lan nua. */
  nccF = nccOMoi();
  var g = String(goiY || '').trim();
  if (g) nccF.ten = g;
  nccXongThi = xong || null;
  go(scrNccTao);
}

function nccOMoi() {
  return {
    mst: '', ten: '', nhom: '', loai: 'Company', dia_chi: '', tinh: '',
    nguoi_lien_he: '', email: '', email_cc: '', email_cc2: '', email_cc3: '',
    dien_thoai: '', so_tk: '', ngan_hang: '', chu_tk: '', tra_xong: 0
  };
}

function nccDoc() {
  if (!nccF) return;
  [['nccMst', 'mst'], ['nccTen', 'ten'], ['nccNhom', 'nhom'], ['nccLoai', 'loai'],
   ['nccDiaChi', 'dia_chi'], ['nccNguoi', 'nguoi_lien_he'], ['nccEmail', 'email'],
   ['nccCc1', 'email_cc'], ['nccCc2', 'email_cc2'], ['nccCc3', 'email_cc3'],
   ['nccDt', 'dien_thoai'], ['nccStk', 'so_tk'], ['nccNh', 'ngan_hang'],
   ['nccChuTk', 'chu_tk']].forEach(function (c) {
    var o = document.getElementById(c[0]);
    if (o) nccF[c[1]] = o.value;
  });
}

async function scrNccTao() {
  if (!nccF) nccF = nccOMoi();
  if (!nccDm) {
    frame('Tạo nhà cung cấp', '<div class="emp"><div class="e1">⏳</div></div>');
    try { nccDm = await api('vagabond.nha_cung_cap.danh_muc', {}); }
    catch (e) {
      frame('Tạo nhà cung cấp', '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
      return;
    }
  }
  vgbCss();
  var f = nccF;

  function o(id, nhan, gt, kieu, mo_ta, bat_buoc) {
    return '<div style="margin-bottom:11px">' +
      '<div style="font-size:12.5px;color:#6b7280;margin-bottom:5px">' + nhan +
      (bat_buoc ? ' <span style="color:#b3261e">*</span>' : '') + '</div>' +
      '<input class="tin" id="' + id + '" value="' + h(gt || '') + '"' +
      (kieu ? ' type="' + kieu + '"' : '') +
      (kieu === 'tel' ? ' inputmode="tel"' : '') +
      ' style="text-align:left;font-size:15px;font-weight:600;padding:0 13px">' +
      (mo_ta ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:4px;line-height:1.5">' + mo_ta + '</div>' : '') +
      '</div>';
  }

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">BƯỚC 1 · ĐỊNH DANH</div>' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.6;margin:4px 0 11px">' +
    'Gõ <b>mã số thuế</b> rồi chạm ra ngoài, máy tự tra cứu và điền hộ tên với địa chỉ. ' +
    'Nhà cung cấp là cá nhân, không có mã số thuế thì bỏ trống ô này và gõ tên tay.</div>' +
    o('nccMst', 'Mã số thuế', f.mst, '', 'Tra cứu qua cổng thông tin doanh nghiệp. Chi nhánh 13 số nhớ giữ nguyên dấu gạch.') +
    '<div id="nccMstKq" style="font-size:12.5px;margin:-4px 0 10px;line-height:1.55"></div>' +
    o('nccTen', 'Tên nhà cung cấp', f.ten, '', '', 1) +
    '<div style="margin-bottom:11px"><div style="font-size:12.5px;color:#6b7280;margin-bottom:5px">Nhóm nhà cung cấp <span style="color:#b3261e">*</span></div>' +
    '<select class="tin" id="nccNhom" style="text-align:left;font-size:15px;font-weight:600;padding:0 13px">' +
    '<option value="">- Chọn nhóm -</option>' +
    (nccDm.nhom || []).map(function (n) {
      return '<option value="' + h(n) + '"' + (f.nhom === n ? ' selected' : '') + '>' + h(n) + '</option>';
    }).join('') + '</select></div>' +
    '<div><div style="font-size:12.5px;color:#6b7280;margin-bottom:5px">Loại</div>' +
    '<select class="tin" id="nccLoai" style="text-align:left;font-size:15px;font-weight:600;padding:0 13px">' +
    '<option value="Company"' + (f.loai === 'Company' ? ' selected' : '') + '>Công ty</option>' +
    '<option value="Individual"' + (f.loai === 'Individual' ? ' selected' : '') + '>Cá nhân</option>' +
    '</select></div></div>';

  html += '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">BƯỚC 2 · LIÊN HỆ</div>' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.6;margin:4px 0 11px">' +
    'Có email thì đơn mua hàng gửi thẳng vào đó. Nhà cung cấp chỉ đặt qua app hay sàn thương mại điện tử ' +
    'thì bỏ trống ô email cũng lưu được, lúc đó mình tự đặt hàng rồi vào đánh dấu đã gửi.</div>' +
    o('nccDiaChi', 'Địa chỉ', f.dia_chi, '', 'Địa chỉ ghi trên hoá đơn.') +
    o('nccNguoi', 'Người đại diện / liên hệ', f.nguoi_lien_he, '', 'Người mình gọi khi cần giục hàng hoặc đối chiếu công nợ.') +
    o('nccEmail', 'Email nhận đơn mua hàng', f.email, 'email', 'Bỏ trống nếu nhà cung cấp này không nhận đơn qua email.') +
    '<div style="border-top:1px dashed #e5e7eb;margin:2px 0 11px;padding-top:11px">' +
    '<div style="font-size:12.5px;color:#374151;font-weight:600;margin-bottom:4px">Các email phụ cần CC</div>' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-bottom:9px;line-height:1.5">' +
    'Có nhà cung cấp muốn gửi cùng lúc cho kế toán và kho của họ. Điền vào đây thì mỗi lần gửi ' +
    'đơn mua hàng máy tự CC thêm, khỏi nhớ.</div>' +
    o('nccCc1', 'Email CC 1', f.email_cc, 'email') +
    o('nccCc2', 'Email CC 2', f.email_cc2, 'email') +
    o('nccCc3', 'Email CC 3', f.email_cc3, 'email') + '</div>' +
    o('nccDt', 'Số điện thoại', f.dien_thoai, 'tel') + '</div>';

  html += '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">BƯỚC 3 · THANH TOÁN</div>' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.6;margin:4px 0 11px">' +
    'Điền sẵn thì lúc lập hồ sơ thanh toán máy tự đổ số tài khoản ra, kế toán khỏi gõ tay từng lần.</div>' +
    o('nccStk', 'Số tài khoản', f.so_tk, '') +
    '<div style="margin-bottom:11px"><div style="font-size:12.5px;color:#6b7280;margin-bottom:5px">Ngân hàng</div>' +
    '<input class="tin" id="nccNh" list="nccNhList" value="' + h(f.ngan_hang || '') + '" ' +
    'placeholder="Gõ vài chữ rồi chọn trong danh sách" ' +
    'style="text-align:left;font-size:15px;font-weight:600;padding:0 13px">' +
    '<datalist id="nccNhList">' +
    (nccDm.ngan_hang || []).map(function (n) { return '<option value="' + h(n) + '"></option>'; }).join('') +
    '</datalist>' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:4px;line-height:1.5">Chọn đúng tên trong danh sách thì đối soát sao kê mới khớp được.</div></div>' +
    o('nccChuTk', 'Chủ tài khoản', f.chu_tk, '', 'Tên in trên thẻ hoặc trên sao kê, thường viết hoa không dấu.') + '</div>';

  var b = frame('Tạo nhà cung cấp', html, {
    footer: '<button class="btn" id="nccLuu" style="margin:0">Lưu hồ sơ nhà cung cấp</button>'
  });

  /* Khoa mem mot o nhap: khong sua duoc, nhung nhin ra ngay la may dien ho.
   Dung readOnly chu khong dung disabled - disabled thi trinh duyet khong
   gui gia tri o do di, ma ham nccDoc() ben duoi doc thang tu DOM. */
function nccKhoaO(cac) {
  (cac || []).forEach(function (o) {
    if (!o) return;
    o.readOnly = true;
    o.dataset.khoa = '1';
    o.style.background = '#f0fdf4';
    o.style.borderColor = '#86efac';
    o.style.color = '#166534';
  });
}

function nccMoO(cac) {
  (cac || []).forEach(function (o) {
    if (!o) return;
    o.readOnly = false;
    delete o.dataset.khoa;
    o.style.background = '';
    o.style.borderColor = '';
    o.style.color = '';
    o.focus();
  });
}

/* Tra cuu ma so thue khi roi o. Chi dien vao nhung o DANG TRONG: nguoi
     dung da go tay ten rieng cho de nho thi may khong duoc de len. */
  var mo = document.getElementById('nccMst');
  if (mo) mo.onblur = async function () {
    var so = (mo.value || '').trim();
    var kq = document.getElementById('nccMstKq');
    if (!so) { if (kq) kq.innerHTML = ''; return; }
    if (kq) kq.innerHTML = '<span style="color:#6b7280">Đang tra cứu ' + h(so) + '...</span>';
    var r;
    try { r = await api('vagabond.api.tra_mst', { mst: so }); }
    catch (e) { r = null; }
    nccDoc();
    if (!r || !r.ok) {
      if (kq) kq.innerHTML = '<span style="color:#b45309">Không tra ra mã số thuế này. ' +
        'Hộ kinh doanh và cá nhân thường không có trên cổng, anh chị vui lòng gõ tên tay.</span>';
      return;
    }
    var oTen = document.getElementById('nccTen');
    var oDc = document.getElementById('nccDiaChi');
    var da = [];
    if (oTen && !(oTen.value || '').trim()) { oTen.value = r.ten || ''; nccF.ten = oTen.value; da.push('tên'); }
    if (oDc && !(oDc.value || '').trim() && r.dia_chi) { oDc.value = r.dia_chi; nccF.dia_chi = r.dia_chi; da.push('địa chỉ'); }
    /* Anh Viet 21/08/2026: o nao may lay tu cong thue thi KHOA lai, kem dau
       tich xanh, de khoi ai sua bay thanh mot cai ten khong khop hoa don.

       Nhung khoa cung thi co ngay ket: cong thue tra ten viet tat hoac ten
       cu, ma nguoi dung khong sua duoc thi ho bo luon man nay. Nen khoa MEM:
       khoa san, va co nut "Sua tay" ngay canh de mo ra. */
    if (da.length) nccKhoaO([oTen, oDc]);
    if (kq) {
      kq.innerHTML = '<span style="color:#0f7a44;font-weight:700">✓ ' + h(r.ten || '') + '</span>' +
        (da.length
          ? '<span style="color:#6b7280"> · máy lấy từ cổng thuế và đã khoá ' + da.join(' và ') +
            '. <a href="#" id="nccMoKhoa" style="color:#0f766e;font-weight:700">Sửa tay</a></span>'
          : '<span style="color:#6b7280"> · giữ nguyên những ô anh chị đã gõ</span>');
    }
    var mk = document.getElementById('nccMoKhoa');
    if (mk) mk.onclick = function (ev) {
      ev.preventDefault();
      nccMoO([oTen, oDc]);
      var k2 = document.getElementById('nccMstKq');
      if (k2) k2.innerHTML = '<span style="color:#b45309">Đang sửa tay. ' +
        'Tên khác với cổng thuế thì hoá đơn điện tử có thể bị từ chối.</span>';
    };
  };

  var lb = document.getElementById('nccLuu');
  if (lb) lb.onclick = async function () {
    nccDoc();
    var f2 = nccF;
    if (!(f2.ten || '').trim()) return toast('Chưa có tên nhà cung cấp. Gõ mã số thuế để máy điền hộ, hoặc gõ tên tay.', 5000);
    if (!(f2.nhom || '').trim()) return toast('Chưa chọn nhóm nhà cung cấp.', 4500);
    if (!await confirmSheet('Lưu hồ sơ nhà cung cấp?',
      'Máy sẽ lập hồ sơ "' + f2.ten + '" kèm địa chỉ, người liên hệ và số tài khoản trong một lần.', 'Lưu')) return;
    busy(1);
    var r;
    try { r = await api('vagabond.nha_cung_cap.tao', f2); }
    catch (e) { busy(0); return toast(errMsg(e), 7000); }
    busy(0);
    toast((r && r.ghi_chu) || 'Đã lập hồ sơ nhà cung cấp.', 6000);
    nccF = null;
    /* Co man nao dang doi khong. Lay ra roi XOA NGAY: khong de lai cai bay
       cho lan sau ai do mo man tao tu man Mua hang lai bi nem di cho khac. */
    var cb = nccXongThi;
    nccXongThi = null;
    if (cb) return cb((r && r.ma) || '', (r && r.ten) || f2.ten);
    back();
  };
}


/* Công nợ NCC: một bộ lọc cho màn và Excel, không tự ghi sổ từ file cũ. */
var cntLoc = {cong_ty:'', trang_thai:'con_no', tu_khoa:'', ky:'', nhom:'', trang:0};
var cntLan = 0;
/* v977 (anh Việt 22/12/2026): thẻ Đối chiếu công nợ, thay thư tay cuối năm của Thu mua. Máy lập biên bản
   từ sổ, Thu mua bấm gửi, nhà cung cấp trả lời ở trang supplier. Cùng màn Công nợ phải trả, không ghi sổ. */
var cntThe = 'hd';
var dcLoc = { cong_ty: '', ky: '', trang_thai: '', nhom: '', tu_khoa: '', trang: 0 };
var DC_CHIP = { chua_gui: ['Chưa gửi', 'x'], cho: ['Chờ trả lời', 'y'], lech: ['Có lệch', 'r'], doi: ['Số đã đổi', 'r'], xong: ['Đã xác nhận', 'g'] };
var DC_MO = null;
try { DC_MO = vgbMoTuDiaChi(location.search, location.pathname, '/cong-no-phai-tra'); } catch (eDcMo) { DC_MO = null; }
function cntTheHtml(chon) {
  return '<div style="margin-bottom:10px">' + kmHangChip([['hd', 'Hoá đơn còn nợ'], ['dc', 'Đối chiếu công nợ']].map(function (x) { return posChipNut('data-cntthe="' + x[0] + '"', x[1], chon === x[0]); }).join('')) + '</div>';
}
function cntTheBam(e) {
  var x = e.target.closest('[data-cntthe]');
  if (!x || x.getAttribute('data-cntthe') === cntThe) return !!x;
  cntThe = x.getAttribute('data-cntthe'); go(scrNoPhaiTra, true); return true;
}
function dcTien(v, t) { return money(v) + ' ' + (t === 'VND' ? 'đ' : t); }
function dcTong(tong, cot) { return Object.keys(tong || {}).map(function (t) { return dcTien(cot ? tong[t][cot] : tong[t], t); }).join(' · ') || '0 đ'; }
function dcLuc(s) { var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}:\d{2})/.exec(s || ''); return m ? m[4] + ' ' + m[3] + '/' + m[2] : ''; }
/* Một câu nói việc đang ở đâu, dưới tên nhà cung cấp. */
function dcCauNcc(r) {
  if (r.chip === 'chua_gui') return 'Chưa gửi đối chiếu';
  if (r.chip === 'xong') return 'Xác nhận lúc ' + dcLuc(r.tra_loi_luc);
  if (r.chip === 'doi') return 'Đã xác nhận nhưng sổ vừa đổi, xem lại rồi gửi lại';
  if (r.chip === 'lech') return (r.so_ncc !== '' ? 'Số của họ ' + dcTien(+r.so_ncc, 'VND') + ', ' : '') + 'báo lúc ' + dcLuc(r.tra_loi_luc);
  return 'Gửi ' + dcLuc(r.gui_luc) + (r.xem_luc ? ', đã mở xem' : ', chưa mở') + ', hạn ' + ngayNgan(r.han);
}
function dcChip(r) { var c = DC_CHIP[r.chip] || DC_CHIP.chua_gui; return hsChip(r.qua_han ? 'Quá hạn trả lời' : c[0], r.qua_han ? 'r' : c[1]); }
async function scrDoiChieuNcc() {
  if (qvChan('CNPT')) return;
  var suaCnpt = coQuyenMua();
  var con = vgbManNay(scrDoiChieuNcc), kq, dauTrang = cntTheHtml('dc');
  var b0 = frame('Công nợ phải trả', dauTrang + '<div class="emp">Đang tính công nợ từng nhà cung cấp...</div>');
  b0.onclick = cntTheBam;
  try { kq = await api('vagabond.doi_chieu_ncc.danh_sach', Object.assign({}, dcLoc)); }
  catch (e) {
    if (!con()) return;
    var bl = frame('Công nợ phải trả', dauTrang + '<div class="card" style="padding:14px"><div style="margin-bottom:10px">' + h(errMsg(e)) + '</div><button class="btn" id="dcThuLai">Tải lại</button></div>');
    bl.onclick = function (ev) { if (ev.target.closest('#dcThuLai')) return go(scrNoPhaiTra, true); cntTheBam(ev); };
    return;
  }
  if (!con()) return;
  dcLoc.cong_ty = kq.cong_ty; dcLoc.ky = kq.ky;
  var cc = { ma: 'dc', tim: { gt: dcLoc.tu_khoa, goiY: 'Tìm nhà cung cấp, mã số thuế...' },
    chang: { nhieu: 1, ds: ['lech', 'doi', 'chua_gui', 'cho', 'xong'].map(function (k) { return { k: k, ten: DC_CHIP[k][0] }; }), dem: kq.dem, chon: dcLoc.trang_thai, tatCa: 'Tất cả' },
    ho: [{ k: 'ky', chon: kq.ky, ds: kq.cac_ky }] };
  var html = dauTrang + '<div class="card" style="padding:14px"><div>Còn phải trả đến ' + ngayNgan(kq.den) + '</div><div style="font-size:23px;font-weight:700">' + h(dcTong(kq.tong)) + '</div>' +
    '<div style="font-size:13px">' + kq.so + ' nhà cung cấp. ' + (kq.het_ky ? 'Số đọc thẳng từ sổ cái.' : 'Số tạm tính, kỳ chưa kết thúc. Nhà cung cấp xem và báo lệch được, xác nhận sau ngày cuối kỳ.') + '</div></div>';
  html += dsCongCu(cc);
  html += '<div style="display:flex;gap:8px"><button class="btn gh" id="dcCongTy" style="flex:1;min-width:0">' + h(kq.cong_ty || 'Chọn công ty') + '</button><button class="btn gh" id="dcNhom" style="flex:1;min-width:0">Nhóm: ' + h(dcLoc.nhom || 'Tất cả') + '</button></div>';
  if (suaCnpt && kq.dem.chua_gui && locKhop(dcLoc.trang_thai, 'chua_gui')) html += '<button class="btn" id="dcLoat" style="margin-top:10px">Gửi ' + kq.dem.chua_gui + ' nhà cung cấp chưa gửi</button>';
  if (suaCnpt && kq.cho_duyet) html += '<button class="btn gh" id="dcDuyet" style="margin-top:10px">Duyệt ' + kq.cho_duyet + ' người nhận mã</button>';
  html += '<div style="height:12px"></div>';
  if (!kq.dong.length) html += '<div class="emp">Không có nhà cung cấp nào theo bộ lọc. Bấm "Tất cả" hoặc chọn kỳ khác.</div>';
  html += kq.dong.map(function (r, i) {
    return '<div class="card" role="button" tabindex="0" data-phim="1" data-dcmo="' + i + '" style="padding:14px;cursor:pointer"><div style="display:flex;justify-content:space-between;gap:10px;align-items:flex-start"><b style="min-width:0;overflow-wrap:anywhere">' + h(r.ten) + '</b>' + dcChip(r) + '</div>' +
      '<div style="font-size:18px;font-weight:700;margin:4px 0 2px">' + h(dcTong(r.tong, 'cuoi')) + '</div><div style="font-size:13px">' + h(dcCauNcc(r)) + (r.so_tep ? ' · ' + r.so_tep + ' tệp' : '') + '</div></div>';
  }).join('');
  if (dcLoc.trang || kq.con_nua) html += '<div style="display:flex;gap:8px"><button class="btn gh" id="dcTruoc" ' + (dcLoc.trang ? '' : 'disabled') + '>Trang trước</button><button class="btn gh" id="dcSau" ' + (kq.con_nua ? '' : 'disabled') + '>Trang sau</button></div>';
  var b = frame('Công nợ phải trả', html), lai = function () { go(scrNoPhaiTra, true); };
  b.onclick = function (e) {
    if (cntTheBam(e)) return;
    var t = e.target.closest('[data-dcmo]'), r = t && kq.dong[Number(t.getAttribute('data-dcmo'))];
    if (r) return go(function () { return scrDoiChieuCt({ cong_ty: kq.cong_ty, ky: kq.ky, ncc: r.ncc }); });
    if (e.target.closest('#dcLoat')) return dcGuiLoat(kq);
    if (e.target.closest('#dcDuyet')) return dcHopDuyet(kq.cong_ty, lai);
    if (e.target.closest('#dcTruoc')) { dcLoc.trang = Math.max(0, dcLoc.trang - 1); return lai(); }
    if (e.target.closest('#dcSau')) { dcLoc.trang++; return lai(); }
    if (e.target.closest('#dcCongTy')) return sheet('Chọn công ty', kq.cac_cong_ty.map(function (x) { return { value: x, label: x }; }), kq.cong_ty, function (x) { dcLoc.cong_ty = x.value; dcLoc.nhom = ''; dcLoc.trang = 0; lai(); }, 'tim');
    if (e.target.closest('#dcNhom')) return sheet('Nhóm nhà cung cấp', [{ value: '', label: 'Tất cả' }].concat(kq.cac_nhom.map(function (x) { return { value: x, label: x }; })), dcLoc.nhom, function (x) { dcLoc.nhom = x.value; dcLoc.trang = 0; lai(); }, 'tim');
  };
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'tim') dcLoc.tu_khoa = v;
    if (k === 'chang') dcLoc.trang_thai = v;
    if (k === 'ky') dcLoc.ky = v;
    dcLoc.trang = 0; lai();
  });
}
/* Gửi lần lượt từng lượt 20; máy chủ nhớ mã cuối nên nhà cung cấp thiếu email không bị thử lại mãi. */
async function dcGuiLoat(kq) {
  if (!await confirmSheet('Gửi đối chiếu cho ' + kq.dem.chua_gui + ' nhà cung cấp?', 'Mỗi nhà cung cấp nhận một email kèm link riêng, số tính từ sổ lúc này' + (kq.het_ky ? '.' : ' (tạm tính, kỳ chưa kết thúc).') +
    '\n\nXem lại số trước khi gửi: email đã gửi không thu lại được. Nhà cung cấp chưa có email sẽ được liệt kê sau khi gửi.', 'Gửi email')) return;
  var da = 0, thieu = [], loi = [], sau = '', r, hong = '';
  busy(1);
  try {
    do {
      r = await api('vagabond.doi_chieu_ncc.gui_loat', { cong_ty: kq.cong_ty, ky: kq.ky, nhom: dcLoc.nhom, tu_khoa: dcLoc.tu_khoa, sau: sau });
      da += r.da_gui; thieu = thieu.concat(r.thieu); loi = loi.concat(r.loi); sau = r.sau;
    } while (r.con > 0);
  } catch (e) { hong = errMsg(e); }
  busy(0);
  go(scrNoPhaiTra, true);
  baoTin((da ? 'Đã gửi ' + da + ' nhà cung cấp.' : 'Chưa gửi được nhà cung cấp nào.') + (hong ? '\n\nDừng giữa chừng: ' + hong : '') +
    (thieu.length ? '\n\nChưa có email, mở từng nhà cung cấp để nhập email hoặc chép link gửi Zalo:\n' + thieu.join('\n') : '') + (loi.length ? '\n\nGửi lỗi, thử lại sau:\n' + loi.join('\n') : ''), 'Kết quả gửi');
}
function dcDongCt(khoi) {
  return khoi.map(function (k) {
    return k.dong.map(function (d) {
      var v = d.phat_sinh ? d.phat_sinh : d.thanh_toan ? -d.thanh_toan : d.dieu_chinh;
      return '<div style="display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-top:1px solid rgba(120,130,150,.22)"><div style="min-width:0"><b>' + h(d.loai) + (d.so_hd ? ' số ' + h(d.so_hd) : '') + '</b><div style="font-size:13px;overflow-wrap:anywhere">' +
        ngayNgan(d.ngay_goc || d.ngay) + ' · ' + h(d.ma) + (d.phat_sinh && d.thanh_toan ? ' · đã trả ' + h(dcTien(d.thanh_toan, k.tien_te)) : '') + '</div></div><b style="white-space:nowrap">' + (v > 0 ? '+' : '') + h(dcTien(v, k.tien_te)) + '</b></div>';
    }).join('');
  }).join('');
}
function dcTraLoiHtml(r) {
  if (!r.tra_loi_luc && !(r.tep || []).length) return '';
  var ra = '<div class="card" style="padding:14px"><b>Nhà cung cấp trả lời</b>';
  if (r.tra_loi_luc) ra += '<div style="font-size:13px;margin-bottom:6px">' + h(r.ten_nguoi) + (r.chuc_vu ? ', ' + h(r.chuc_vu) : '') + ' · ' + dcLuc(r.tra_loi_luc) + '</div>';
  if ((r.chip === 'xong' || r.chip === 'doi') && r.xn && r.xn.noi) ra += '<div style="font-size:13px;margin-bottom:6px;overflow-wrap:anywhere">Mã gửi tới ' + h(r.xn.noi) + ' · địa chỉ mạng ' + h(r.xn.ip || 'không rõ') + '</div>';
  if (r.chip === 'xong') ra += '<div>Đã xác nhận còn lại <b>' + h(dcTong(r.tong, 'cuoi')) + '</b>.</div>';
  if (r.chip === 'doi') ra += '<div>Đã xác nhận còn lại <b>' + h(dcTong(r.tong_luu, 'cuoi')) + '</b>. Sổ nay là <b>' + h(dcTong(r.tong, 'cuoi')) + '</b>. Kiểm chứng từ vừa thêm hoặc sửa, đúng thì gửi lại.</div>';
  if (r.so_ncc !== '' && r.chip !== 'xong' && r.chip !== 'doi') ra += '<div>Số của họ: <b>' + h(dcTien(+r.so_ncc, 'VND')) + '</b>' + (r.tong.VND ? ', lệch <b>' + h(dcTien(r.so_ncc - r.tong.VND.cuoi, 'VND')) + '</b> so với sổ' : '') + '</div>';
  if (r.ghi_chu && r.chip !== 'xong' && r.chip !== 'doi') ra += '<div style="white-space:pre-line;overflow-wrap:anywhere;margin-top:4px">' + h(r.ghi_chu) + '</div>';
  ra += (r.tep || []).map(function (f, i) { return '<button class="btn gh" data-dctep="' + i + '" style="margin-top:8px;text-align:left;overflow-wrap:anywhere">📎 ' + h(f.ten) + '</button>'; }).join('');
  return ra + '</div>';
}
/* Ai được nhận mã 6 số để xác nhận công nợ. Email trên hồ sơ nhà cung cấp dùng luôn; nơi nhận khác thì Kế toán duyệt (xac_minh_ncc.py). */
function dcNoi(email, sdt) { return [email, sdt ? 'Zalo 0' + sdt : ''].filter(Boolean).join(', '); }
function dcNhanMaHtml(x) {
  if (!x) return '';
  var dang = dcNoi(x.email, x.sdt), cho = dcNoi(x.cho_email, x.cho_sdt);
  return '<div class="card" style="padding:14px"><div style="display:flex;justify-content:space-between;gap:10px;align-items:flex-start"><b>Người nhận mã xác nhận</b>' + (x.cho ? hsChip('Chờ duyệt', 'y') : dang ? hsChip('Đang dùng', 'g') : hsChip('Chưa có', 'x')) + '</div>' +
    (dang ? '<div style="margin-top:4px;overflow-wrap:anywhere">' + h(dang) + '</div><div style="font-size:13px">' + (x.tu_ho_so ? 'Lấy từ hồ sơ nhà cung cấp.' : 'Duyệt bởi ' + h(x.nguoi_duyet)) + '</div>' : '') +
    (x.cho ? '<div style="margin-top:6px;overflow-wrap:anywhere">Đề nghị: <b>' + h(cho) + '</b></div><div style="font-size:13px">' + h(x.nguoi_de_nghi) + ' đề nghị. ' + dcKhop(x) + '</div>' : '') +
    (!dang ? '<div style="font-size:13px;margin-top:4px">Email trên hồ sơ nhà cung cấp được dùng khi gửi đối chiếu. Chưa có thì họ chưa đăng nhập được.</div>' : '') + dcVaoHtml(x) +
    (x.cho && x.duoc_duyet ? '<div style="display:flex;gap:8px;margin-top:10px"><button class="btn gh" data-dcxm="0" style="flex:1;margin:0">Không duyệt</button>' + (x.cua_toi ? '' : '<button class="btn" data-dcxm="1" style="flex:1;margin:0">Duyệt</button>') + '</div>' : '') +
    '<button class="btn gh" id="dcNhanMa" style="margin-top:8px">' + (dang || x.cho ? 'Đổi người nhận mã' : 'Đặt người nhận mã') + '</button></div>';
}
/* v1060: ai đăng nhập được Cổng nhà cung cấp, và email khai trùng ở nhà cung cấp khác thì bị khoá. */
function dcVaoHtml(x) {
  return ((x.vao || []).length ? '<div style="font-size:13px;margin-top:6px;overflow-wrap:anywhere">Đăng nhập Cổng nhà cung cấp bằng: <b>' + h(x.vao.join(', ')) + '</b></div>' : '') +
    ((x.trung || []).length ? '<div style="font-size:13px;margin-top:6px;color:#b3261e;font-weight:700">Email trên hồ sơ trùng với ' + h(x.trung.join(', ')) + ' nên bị khoá đăng nhập. Sửa hồ sơ bên khai nhầm, hoặc đặt người nhận mã để Kế toán duyệt.</div>' : '');
}
function dcKhop(x) { return !x.cho_email ? 'Gọi lại nhà cung cấp để kiểm số này.' : x.khop_ho_so ? 'Email có trên hồ sơ nhà cung cấp.' : 'Email KHÔNG có trên hồ sơ nhà cung cấp, gọi lại để kiểm.'; }
function dcGoiDuyet(cty, x, dongY) { return api('vagabond.xac_minh_ncc.duyet', { cong_ty: cty, ncc: x.ncc, email: x.cho_email, sdt: x.cho_sdt, dong_y: dongY }); }
function dcHopNhanMa(r, lai) {
  var x = r.xm || {}, o = 'style="width:100%;height:46px;padding:0 12px;font-size:16px;font-weight:400;text-align:left;margin:6px 0 12px"';
  var k = hopKhung('Người nhận mã xác nhận', '<div style="font-size:14px;margin-bottom:10px">Mã 6 số gửi tới đây mỗi lần ' + h(r.ten) + ' xác nhận công nợ. Nhập email của kế toán bên họ, thêm số Zalo nếu muốn. Biên bản đã xác nhận gửi về email. Email có trên hồ sơ nhà cung cấp thì dùng ngay, nơi nhận khác thì Kế toán duyệt.</div>' +
    '<label for="dcXmEmail" style="font-size:14px;font-weight:700">Email</label><input class="tin" id="dcXmEmail" type="email" autocomplete="off" value="' + h(x.cho_email || x.email || '') + '" ' + o + '>' +
    '<label for="dcXmSdt" style="font-size:14px;font-weight:700">Số Zalo (không bắt buộc)</label><input class="tin" id="dcXmSdt" type="tel" autocomplete="off" value="' + h(x.cho_sdt || x.sdt ? '0' + (x.cho_sdt || x.sdt) : '') + '" ' + o + '><div data-dcloi role="alert" style="color:#b3261e;font-size:14px;font-weight:700"></div>',
    '<button class="btn" data-dcxmgui style="flex:1;margin:0">Lưu người nhận mã</button>');
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) return k.dong();
    var nut = e.target.closest('[data-dcxmgui]');
    if (!nut || nut.disabled) return;
    nut.disabled = true;
    try {
      var kq = await api('vagabond.xac_minh_ncc.de_nghi', { cong_ty: r.cong_ty, ncc: r.ncc, email: k.box.querySelector('#dcXmEmail').value, sdt: k.box.querySelector('#dcXmSdt').value });
      k.dong(); toast(kq && kq.xong ? 'Email có trên hồ sơ, dùng được ngay.' : 'Đã gửi Kế toán duyệt.', 3000); lai();
    } catch (loi) { nut.disabled = false; k.box.querySelector('[data-dcloi]').textContent = errMsg(loi); }
  };
}
/* Kế toán duyệt lần lượt trong một hộp, khỏi mở từng nhà cung cấp. */
async function dcHopDuyet(cty, lai) {
  var kq, xong = {};
  busy(1);
  try { kq = await api('vagabond.xac_minh_ncc.ds_cho', { cong_ty: cty }); } catch (e) { busy(0); return baoTin(errMsg(e), 'Chưa mở được'); }
  busy(0);
  var k = hopKhung('Duyệt người nhận mã', '<div style="font-size:14px;margin-bottom:6px">Email này đăng nhập được Cổng nhà cung cấp, xem đơn mua và công nợ, nhận mã xác nhận. Chỉ duyệt khi chắc là của nhà cung cấp.</div><div data-dcds></div>'), than = k.box.querySelector('[data-dcds]');
  function veDuyet() {
    than.innerHTML = kq.dong.map(function (x, i) {
      return '<div style="padding:12px 0;border-top:1px solid rgba(120,130,150,.22)"><b>' + h(x.ten) + '</b><div style="overflow-wrap:anywhere">' + h(dcNoi(x.cho_email, x.cho_sdt)) + '</div><div style="font-size:13px">' + h(x.nguoi_de_nghi) + ' đề nghị. ' + dcKhop(x) + '</div>' +
        (xong[i] ? '<div style="font-size:14px;font-weight:700;margin-top:6px">' + h(xong[i]) + '</div>' : '<div style="display:flex;gap:8px;margin-top:8px"><button class="btn gh" data-dckhong="' + i + '" style="flex:1;margin:0">Không duyệt</button>' +
          (x.cua_toi ? '' : '<button class="btn" data-dcduyet="' + i + '" style="flex:1;margin:0">Duyệt</button>') + '</div>' + (x.cua_toi ? '<div style="font-size:13px;margin-top:4px">Bạn đề nghị nên người khác duyệt.</div>' : '')) + '</div>';
    }).join('') || '<div class="emp">Không còn đề nghị nào chờ duyệt.</div>';
  }
  veDuyet();
  var dong = function () { k.dong(); lai(); }, dangGui = false;
  k.ov.onclick = function (e) { if (e.target === k.ov) dong(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) return dong();
    var co = e.target.closest('[data-dcduyet]'), nut = co || e.target.closest('[data-dckhong]');
    if (!nut || dangGui) return;
    var i = Number(nut.getAttribute(co ? 'data-dcduyet' : 'data-dckhong'));
    dangGui = true; busy(1);
    try { await dcGoiDuyet(cty, kq.dong[i], co ? 1 : 0); xong[i] = co ? 'Đã duyệt' : 'Đã bỏ đề nghị'; } catch (loi) { xong[i] = errMsg(loi); }
    dangGui = false; busy(0); veDuyet();
  };
}
/* Một nhà cung cấp: nút cần bấm ở đầu, rồi câu trả lời của họ, rồi số và từng chứng từ. */
async function scrDoiChieuCt(ts) {
  if (qvChan('CNPT')) return;
  var suaCnpt = coQuyenMua();
  var con = vgbManNay(scrDoiChieuCt), r;
  frame('Đối chiếu công nợ', '<div class="emp">Đang đọc sổ...</div>');
  try { r = await api('vagabond.doi_chieu_ncc.chi_tiet', ts); }
  catch (e) {
    if (!con()) return;
    var bl = frame('Đối chiếu công nợ', '<div class="card" style="padding:14px"><div style="margin-bottom:10px">' + h(errMsg(e)) + '</div><button class="btn">Tải lại</button></div>');
    bl.querySelector('.btn').onclick = function () { go(function () { return scrDoiChieuCt(ts); }, true); };
    return;
  }
  if (!con()) return;
  var khoa = { cong_ty: r.cong_ty, ky: r.ky, ncc: r.ncc }, lai = function () { go(function () { return scrDoiChieuCt(khoa); }, true); };
  var nutGui = { chua_gui: 'Gửi email đối chiếu', cho: 'Gửi nhắc lại', lech: 'Trả lời và gửi lại', doi: 'Gửi lại số mới' }[r.chip];
  var html = '<div class="card" style="padding:14px"><div style="display:flex;justify-content:space-between;gap:10px;align-items:flex-start"><b style="font-size:17px;min-width:0;overflow-wrap:anywhere">' + h(r.ten) + '</b>' + dcChip(r) + '</div>' +
    '<div style="font-size:13px;margin:4px 0 12px">' + h(r.ten_ky) + ' · ' + h(dcCauNcc(r)) + (r.nguoi_gui ? ' · người gửi ' + h(r.nguoi_gui) : '') + '</div>' +
    (suaCnpt && nutGui && (r.khoi.length || r.bb) ? '<button class="btn" id="dcGui">' + nutGui + '</button>' : '') +
    '<div style="display:flex;gap:8px;margin-top:8px">' + (suaCnpt && (r.khoi.length || r.bb) && r.chip !== 'doi' ? '<button class="btn gh" id="dcLink" style="flex:1;min-width:0">Chép link Zalo</button>' : '') + '<button class="btn gh" id="dcPdf" style="flex:1;min-width:0">Tải biên bản</button></div></div>';
  html += dcTraLoiHtml(r) + (suaCnpt ? dcNhanMaHtml(r.xm) : '');
  if (r.phan_hoi) html += '<div class="card" style="padding:14px"><b>Thu mua đã trả lời</b><div style="white-space:pre-line;overflow-wrap:anywhere;margin-top:4px">' + h(r.phan_hoi) + '</div></div>';
  html += r.khoi.map(function (k) {
    return '<div class="card" style="padding:14px"><b>Số trên sổ, từ ' + ngayNgan(r.tu) + ' đến ' + ngayNgan(r.den) + '</b>' + [['Số dư đầu kỳ', k.dau], ['Phát sinh trong kỳ', k.phat_sinh], ['Đã thanh toán', k.thanh_toan], ['Điều chỉnh, cấn trừ', k.dieu_chinh], ['Còn lại', k.cuoi]].map(function (x, i) {
      return '<div style="display:flex;justify-content:space-between;gap:10px;padding:8px 0' + (i === 4 ? ';font-weight:700;border-top:1px solid currentColor' : '') + '"><span>' + x[0] + '</span><span style="white-space:nowrap">' + h(dcTien(x[1], k.tien_te)) + '</span></div>'; }).join('') + '</div>';
  }).join('') || '<div class="emp">Không có công nợ hay phát sinh trong kỳ này.</div>';
  var ct = dcDongCt(r.khoi);
  if (ct) html += '<div class="card" style="padding:14px"><b>Chứng từ trong kỳ</b><div style="font-size:13px;margin-bottom:6px">Nhà cung cấp thấy đúng danh sách này.</div>' + ct + '</div>';
  if (suaCnpt && r.co_link) html += '<button class="btn gh" id="dcDoi">Đăng xuất nhà cung cấp khỏi mọi máy</button>';
  var b = frame('Đối chiếu công nợ', html);
  b.onclick = async function (e) {
    var t = e.target.closest('[data-dctep]'), x;
    if (t) { x = r.tep[Number(t.getAttribute('data-dctep'))]; return window.open('/api/method/vagabond.doi_chieu_ncc.tai_tep?ma=' + encodeURIComponent(r.bb) + '&tep=' + encodeURIComponent(x.ma), '_blank', 'noopener'); }
    if (e.target.closest('#dcPdf')) return window.open('/api/method/vagabond.doi_chieu_ncc.tai_bien_ban?cong_ty=' + encodeURIComponent(r.cong_ty) + '&ky=' + encodeURIComponent(r.ky) + '&ncc=' + encodeURIComponent(r.ncc), '_blank', 'noopener');
    if (e.target.closest('#dcGui')) return dcHopGui(r, khoa, lai);
    if (e.target.closest('#dcNhanMa')) return dcHopNhanMa(r, lai);
    if ((t = e.target.closest('[data-dcxm]'))) {
      var dongY = Number(t.getAttribute('data-dcxm'));
      if (dongY && !await confirmSheet('Duyệt người nhận mã?', dcNoi(r.xm.cho_email, r.xm.cho_sdt) + ' sẽ đăng nhập được Cổng nhà cung cấp và xác nhận công nợ thay ' + r.ten + '. ' + dcKhop(r.xm), 'Duyệt')) return;
      busy(1);
      try { await dcGoiDuyet(r.cong_ty, Object.assign({ ncc: r.ncc }, r.xm), dongY); } catch (loi3) { busy(0); return baoTin(errMsg(loi3), 'Chưa lưu được'); }
      busy(0); toast(dongY ? 'Đã duyệt người nhận mã.' : 'Đã bỏ đề nghị.', 3000); return lai();
    }
    if (e.target.closest('#dcLink')) {
      if (r.chip === 'chua_gui' && !await confirmSheet('Lấy link gửi Zalo?', 'Link mở trang đăng nhập. Nhà cung cấp nhập email, nhận mã 6 số rồi mới thấy số. Máy ghi nhà cung cấp này là đã gửi, hạn trả lời ' + ngayNgan(r.han_moi) + '.', 'Lấy link')) return;
      busy(1);
      try { x = await api('vagabond.doi_chieu_ncc.chep_link', khoa); } catch (loi) { busy(0); return baoTin(errMsg(loi), 'Chưa lấy được link'); }
      busy(0); return dcHopLink(x.link, r, lai);
    }
    if (e.target.closest('#dcDoi')) {
      if (!await confirmSheet('Đăng xuất nhà cung cấp khỏi mọi máy?', 'Mọi máy đang mở Cổng nhà cung cấp của họ bị thoát ngay. Muốn vào lại phải nhận mã 6 số mới qua email.', 'Đăng xuất', true)) return;
      busy(1);
      try { await api('vagabond.doi_chieu_ncc.doi_link', { cong_ty: r.cong_ty, ncc: r.ncc }); } catch (loi2) { busy(0); return baoTin(errMsg(loi2), 'Chưa đăng xuất được'); }
      busy(0); toast('Đã đăng xuất nhà cung cấp khỏi mọi máy.', 4000); lai();
    }
  };
}
function dcHopLink(link, r, lai) {
  var k = hopKhung('Link của ' + r.ten, '<div style="font-size:14px;margin-bottom:8px">Dán vào Zalo cho nhà cung cấp. Họ mở link, nhập email và mã 6 số thì mới thấy số.' + (((r.xm || {}).vao || []).length ? ' Email đăng nhập: <b style="overflow-wrap:anywhere">' + h(r.xm.vao.join(', ')) + '</b>.' : '</div><div style="font-size:14px;font-weight:700;color:#b3261e;margin-bottom:8px">Chưa có email nào đăng nhập được. Bấm Đặt người nhận mã trước, rồi mới gửi link.') + '</div><input class="tin" readonly value="' + h(link) + '" style="width:100%;height:46px;font-size:16px;font-weight:400;text-align:left;padding:0 12px">',
    '<button class="btn" data-dcchep style="flex:1;margin:0">Chép link</button>');
  var xong = function () { k.dong(); lai(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) return xong();
    if (!e.target.closest('[data-dcchep]')) return;
    try { await navigator.clipboard.writeText(link); toast('Đã chép link, dán vào Zalo.', 3000); xong(); }
    catch (loi) { var o = k.box.querySelector('input'); o.focus(); o.select(); toast('Giữ vào ô link rồi chọn Sao chép.', 4000); }
  };
  k.ov.onclick = function (e) { if (e.target === k.ov) xong(); };
}
function dcHopGui(r, khoa, lai) {
  /* Có lệch, Số đã đổi: nhà cung cấp chỉ dùng Zalo cũng nhận được câu trả lời và số mới, bằng nút thứ hai. */
  var lech = r.chip === 'lech', quaZalo = lech || r.chip === 'doi', o = 'style="width:100%;font-size:16px;font-weight:400;text-align:left;margin:6px 0 12px;';
  var k = hopKhung(lech ? 'Trả lời nhà cung cấp' : 'Gửi email đối chiếu', '<div style="font-size:14px;margin-bottom:10px">' + h(r.ten) + ', còn lại đến ' + ngayNgan(r.den) + ': <b>' + h(dcTong(r.tong, 'cuoi')) + '</b>' + (r.het_ky ? '' : ' (tạm tính)') + '. Hạn trả lời ' + ngayNgan(r.han_moi) + '.</div>' +
    '<label for="dcEmail" style="font-size:14px;font-weight:700">Email nhận, nhiều email cách nhau dấu phẩy</label><input class="tin" id="dcEmail" type="email" multiple autocomplete="off" value="' + h(r.email) + '" ' + o + 'height:46px;padding:0 12px">' +
    '<label for="dcTraLoi" style="font-size:14px;font-weight:700">' + (lech ? 'Câu trả lời cho chỗ lệch' : 'Lời nhắn thêm (không bắt buộc)') + '</label><textarea class="tin" id="dcTraLoi" rows="4" maxlength="1000" placeholder="' + (lech ? 'Ví dụ: đã bổ sung hoá đơn số 123, xem lại số mới' : '') + '" ' + o + 'height:auto;padding:10px 12px;line-height:1.5"></textarea><div data-dcloi role="alert" style="color:#b3261e;font-size:14px;font-weight:700"></div>',
    (quaZalo ? '<button class="btn gh" data-dcgui="zalo" style="flex:1;margin:0">Gửi qua Zalo</button>' : '') + '<button class="btn" data-dcgui="email" style="flex:1;margin:0">Gửi email</button>');
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) return k.dong();
    var nut = e.target.closest('[data-dcgui]');
    if (!nut || nut.disabled) return;
    var zalo = nut.getAttribute('data-dcgui') === 'zalo', cacNut = k.box.querySelectorAll('[data-dcgui]'), khoaNut = function (v) { for (var i = 0; i < cacNut.length; i++) cacNut[i].disabled = v; };
    khoaNut(true);
    try {
      var kq = await api('vagabond.doi_chieu_ncc.' + (zalo ? 'chep_link' : 'gui'), Object.assign({ phan_hoi: k.box.querySelector('#dcTraLoi').value, lan: r.so_lan_gui }, zalo ? { moi: 1 } : { email: k.box.querySelector('#dcEmail').value }, khoa));
      k.dong();
      if (zalo && kq.link) return dcHopLink(kq.link, r, lai);
      toast(kq.da_gui_roi ? 'Người khác vừa gửi nhà cung cấp này. Màn đã tải lại.' : 'Đã gửi email cho nhà cung cấp.', 4000); lai();
    } catch (loi) { khoaNut(false); k.box.querySelector('[data-dcloi]').textContent = errMsg(loi); }
  };
}
function cntThamSo() { return Object.assign({}, cntLoc); }
function cntTien(kq, khoa) {
  return Object.keys(kq[khoa] || {}).map(function (t) { return money(kq[khoa][t]) + ' ' + h(t); }).join(' · ') || '0';
}
function cntBuoc(r) {
  /* Dư bằng 0 có thể do bù trừ, không chứng minh đã chuyển tiền hoặc có UNC. */
  return tienTrinhPhieu([{ten:'Ghi sổ',xong:true},
    {ten:'Kiểm khoản đã trả',dang:r.con_no > 0},
    {ten:'Phân bổ'},
    {ten:'Hết dư nợ',xong:r.con_no === 0}]);
}
async function scrNoPhaiTra() {
  if (qvChan('CNPT')) return;
  var suaCnpt = coQuyenMua();
  /* v977: mở từ tin Zalo thì vào thẳng nhà cung cấp, một lần; lùi về là thẻ Đối chiếu công nợ. */
  if (DC_MO) { var moDc = DC_MO; DC_MO = null; cntThe = 'dc'; return go(function () { return scrDoiChieuCt({ ma: moDc }); }); }
  if (cntThe === 'dc') { cntLan++; return scrDoiChieuNcc(); }
  var lan = ++cntLan, loc = cntThamSo(), kq;
  frame('Công nợ phải trả', '<div class="emp">Đang đọc dư hóa đơn...</div>');
  try { kq = await api('vagabond.cong_no_ncc.danh_sach', loc); }
  catch (e) {
    if (lan !== cntLan) return;
    if (qvLoi(e, 'CNPT')) return;
    var loi = frame('Công nợ phải trả', '<div class="card">' + h(e.message || 'Chưa đọc được công nợ.') + '<button class="btn" id="cntThuLai">Tải lại</button></div>');
    loi.querySelector('#cntThuLai').onclick = function () { go(scrNoPhaiTra, true); }; return;
  }
  if (lan !== cntLan) return;
  cntTkCoChon = kq.tk_co_chon || [];
  cntLanDong = kq.dong;
  cntLoc.cong_ty = kq.cong_ty;
  var html = cntTheHtml('hd') + '<div class="card" style="padding:12px"><b>Dư hóa đơn theo bộ lọc</b><div style="font-size:23px;font-weight:800">' + cntTien(kq,'tong_theo_tien') + '</div>' +
    '<div>' + kq.so_hd + ' hóa đơn · ' + kq.so_ncc + ' NCC</div><div style="font-size:12px">Dư hiện tại ' + ngayNgan(kq.ngay_doc) + '. Chưa bù trả trước/bút toán khác.</div></div>';
  html += '<button class="btn gh" id="cntCongTy">' + h(kq.cong_ty || 'Chọn công ty') + '</button>';
  var cc = {ma:'cnt',tim:{gt:cntLoc.tu_khoa,goiY:'Tìm NCC, mã ERP, số hóa đơn...'},
    xuat:{man:'cong_no_ncc',loc:cntThamSo,so:kq.so_hd},
    chang:{nhieu:1,ds:[['con_no','Còn nợ'],['qua_han','Quá hạn'],['mot_phan','Giảm một phần'],['het_no','Hết dư nợ']].map(function(s){return {k:s[0],ten:s[1]};}),
      dem:Object.assign({'':kq.dem.tat_ca},kq.dem),chon:cntLoc.trang_thai==='tat_ca'?'':cntLoc.trang_thai,tatCa:'Tất cả'},
    ho:[{k:'ngay',chon:cntLoc.ky,tatCa:'Mọi ngày HĐ',ds:[{k:'thang_nay',ten:'Tháng này'},{k:'thang_truoc',ten:'Tháng trước'},{k:'7_ngay',ten:'7 ngày'}]}]};
  html += dsCongCu(cc);
  html += '<button class="btn gh" id="cntNhom">Nhóm NCC: ' + h(cntLoc.nhom || 'Tất cả') + '</button>';
  html += '<div class="card" style="padding:10px"><button class="btn" id="cntHuongDan">Khoản đã trả trước ERP</button></div>';
  if (!kq.dong.length) html += '<div class="emp">Không có hóa đơn theo bộ lọc. Thử “Tất cả”, “Mọi ngày HĐ” hoặc chọn công ty khác.</div>';
  html += kq.dong.map(function (r,i) {
    return '<div class="card" style="padding:12px"><b>' + h(r.supplier_name) + '</b><div style="font-size:12px">' + h(r.ma_ncc) + ' · HĐ ' + h(r.bill_no || 'chưa có số NCC') + '</div>' +
      '<div>' + h(r.name) + ' · ' + ngayNgan(r.ngay) + '</div><b>' + money(r.con_no) + ' ' + h(r.account_currency) + '</b> ' +
      '<span class="badge">' + h(r.trang_thai) + (r.tre_ngay ? ' · trễ ' + r.tre_ngay + ' ngày' : '') + '</span>' + cntBuoc(r) +
      cntDongCho(r, kq.ke_toan) + (suaCnpt ? cntDongPhiDt(r) : '') +
      (suaCnpt && r.con_no > 0 ? '<button class="btn" data-cntcan="' + i + '">Cấn trừ công nợ</button>' : '') +
      (suaCnpt ? '<button class="btn gh" data-cntdong="' + i + '">Xem chứng từ</button>' : '') + '</div>';
  }).join('');
  html += '<div style="display:flex;gap:8px"><button class="btn gh" id="cntTruoc" ' + (cntLoc.trang ? '' : 'disabled') + '>Trang trước</button><button class="btn gh" id="cntSau" ' + (kq.con_nua ? '' : 'disabled') + '>Trang sau</button></div>';
  if (suaCnpt) html += '<button class="btn gh" id="cntSo">Mở báo cáo công nợ lõi</button>';
  var b = frame('Công nợ phải trả', html);
  b.onclick = function (e) {
    if (cntTheBam(e)) return;
    var can = e.target.closest('[data-cntcan]');
    if (can) return cntCanTru(kq.dong[Number(can.getAttribute('data-cntcan'))]);
    var dy = e.target.closest('[data-cntduyet]');
    if (dy) return cntDuyetTruocErp(dy.getAttribute('data-cntduyet'), dy.getAttribute('data-cntco'));
    var bo = e.target.closest('[data-cntbo]');
    if (bo) return cntBoTruocErp(bo.getAttribute('data-cntbo'));
    var pd = e.target.closest('[data-cntphidt]');
    if (pd) return cntMoPhiDt(kq.dong[Number(pd.getAttribute('data-cntphidt'))]);
    var t = e.target.closest('[data-cntdong]');
    if (t) return cntXuLy(kq.dong[Number(t.getAttribute('data-cntdong'))]);
  };
  dsCongCuNoi(b,cc,function(k,v) {
    if(k==='tim') cntLoc.tu_khoa=v;
    if(k==='chang') cntLoc.trang_thai=v || 'tat_ca';
    if(k==='ngay') cntLoc.ky=v;
    cntLoc.trang=0;go(scrNoPhaiTra,true);
  });
  b.querySelector('#cntCongTy').onclick = function () { sheet('Chọn công ty', kq.cac_cong_ty.map(function (x) {return {value:x,label:x};}),cntLoc.cong_ty,function (x) {cntLoc.cong_ty=x.value;cntLoc.trang=0;go(scrNoPhaiTra,true);},true); };
  b.querySelector('#cntNhom').onclick = function () { sheet('Nhóm NCC', [{value:'',label:'Tất cả'}].concat(kq.cac_nhom.map(function (x) {return {value:x,label:x};})),cntLoc.nhom,function(x) {cntLoc.nhom=x.value;cntLoc.trang=0;go(scrNoPhaiTra,true);},true); };
  b.querySelector('#cntTruoc').onclick = function () {cntLoc.trang=Math.max(0,cntLoc.trang-1);go(scrNoPhaiTra,true);};
  b.querySelector('#cntSau').onclick = function () {cntLoc.trang++;go(scrNoPhaiTra,true);};
  b.querySelector('#cntHuongDan').onclick = cntHuongDan;
  if (suaCnpt) b.querySelector('#cntSo').onclick = function () { window.open('/desk/query-report/Accounts%20Payable?company='+encodeURIComponent(cntLoc.cong_ty),'_blank','noopener'); };

}
function cntHuongDan() {
  baoTin('1. Kiểm đúng NCC, số hóa đơn, ngày và tiền đã trả trên file cũ cùng chứng từ ngân hàng/tiền mặt.\n\n2. ERP đã có phiếu thanh toán đã ghi sổ: kế toán dùng Cấn khoản đã trả hoặc Đối chiếu thanh toán lõi để phân bổ vào đúng hóa đơn. Không tạo phiếu chi lần hai.\n\n3. ERP chưa có chứng từ: chuyển bằng chứng cho kế toán kiểm số dư chuyển đổi và lập chứng từ thanh toán/bù trừ phù hợp. Không tạo lại đơn mua hay nhập kho; không chuyển tiền thêm.\n\n4. Tải lại và kiểm dư hóa đơn cùng báo cáo công nợ lõi. Chỉ phần đã phân bổ hợp lệ mới giảm nợ.', 'Khoản đã trả trước ERP');
}
function cntXuLy(r) {
  var ds=[{value:'hoa_don',label:'Mở hóa đơn ERP'}, {value:'huong_dan',label:'Hướng dẫn khoản đã trả trước ERP'}];
  if (hsCoQuyenCanCoc()) {
    if (r.con_no > 0 && r.account_currency === 'VND' && r.currency === 'VND') ds.unshift({value:'can',label:hsCocLan ? 'Kiểm lần cấn đang chờ' : 'Cấn khoản đã trả (có sao kê)'});
    ds.push({value:'loi',label:'Đối chiếu thanh toán lõi (kế toán)'});
  }
  sheet('HĐ ' + (r.bill_no || r.name),ds,'',function (x) {
    if(x.value==='huong_dan') return cntHuongDan();
    if(x.value==='can') {
      var xong=function () {go(scrNoPhaiTra,true);};
      if(hsCocLan) return hsThuLaiCanCoc(xong);
      return cntCanTru(r);
    }
    var url=x.value==='hoa_don' ? '/desk/purchase-invoice/'+encodeURIComponent(r.name) :
      '/desk/payment-reconciliation?company='+encodeURIComponent(r.company)+'&party_type=Supplier&party='+encodeURIComponent(r.supplier)+'&receivable_payable_account='+encodeURIComponent(r.credit_to);
    window.open(url,'_blank','noopener');
  });
}

/* v673: Cấn trừ hoá đơn phí đối tác theo đối soát. Máy tính phí đối tác đã giữ
   trong kỳ (từ các báo cáo đã nhận ở Đối soát nhà cung cấp), đặt vào đúng hoá
   đơn bán còn dư hoặc tài khoản chờ tiền về; kế toán lập phiếu, kế toán trưởng
   xác nhận mới ghi sổ. Một chỗ duy nhất: dòng hoá đơn ở Công nợ phải trả. */
function cntCoQuyenPhiDt() {
  return ['Accounts User','Accounts Manager','System Manager'].some(function (v) { return hasRole(v); });
}
function cntDongPhiDt(r) {
  var p = r.phieu_phi || [];
  if (!p.length) return '';
  var i = cntLanDong.indexOf(r);
  return '<div class="card" style="padding:8px 10px;margin:8px 0;background:#fff7e6;font-size:13px">' +
    '<span class="badge" style="background:#fef0c7;color:#93370d">Chờ xác nhận</span> Phiếu cấn trừ phí ' + h(p[0].name) +
    ' · ' + money(p[0].tong_bu) + ' đ' + (p.length > 1 ? ' và ' + (p.length - 1) + ' phiếu khác' : '') +
    '<button class="btn gh" data-cntphidt="' + i + '" style="margin:6px 0 0">Mở phiếu cấn trừ phí</button></div>';
}
var cntLanDong = [];
var CNT_PD_CHIP = 'min-height:44px;display:inline-flex;align-items:center';
var cntPd = null;
function cntMoPhiDt(r) {
  cntPd = {hoa_don: r.name, doi_tac: '', loai: '', tu: '', den: ''};
  go(scrCntPhiDt);
}
function cntPdTien(v) { return money(Math.round(Number(v) || 0)) + ' đ'; }
function cntPdChip(tt) {
  var m = {'Nháp': ['#fef0c7', '#93370d', 'Chờ xác nhận'], 'Đã cấn trừ': ['#dcfae6', '#067647', 'Đã cấn trừ'],
    'Chờ đối soát': ['#fef0c7', '#93370d', 'Chờ hoá đơn bán'], 'Cần kiểm tra': ['#fee4e2', '#b42318', 'Cần kiểm tra'],
    'Đã hủy': ['#f2f4f7', '#475467', 'Đã huỷ']}[tt] || ['#f2f4f7', '#475467', tt || 'Nháp'];
  return '<span class="badge" style="background:' + m[0] + ';color:' + m[1] + '">' + h(m[2]) + '</span>';
}
async function scrCntPhiDt() {
  var lan = ++cntLan, kq;
  frame('Cấn trừ phí đối tác', '<div class="emp">Đang tính phí đối tác đã giữ theo đối soát...</div>');
  try { kq = await api('vagabond.can_tru_phi.de_xuat', Object.assign({}, cntPd)); }
  catch (e) {
    if (lan !== cntLan) return;
    var l = frame('Cấn trừ phí đối tác', '<div class="card">' + h(e.message || 'Chưa tính được.') + '<button class="btn" id="cntPdLai">Tải lại</button></div>');
    l.querySelector('#cntPdLai').onclick = function () { go(scrCntPhiDt, true); }; return;
  }
  if (lan !== cntLan) return;
  var hd = kq.hoa_don, ky = kq.ky;
  cntPd.doi_tac = kq.doi_tac || ''; cntPd.loai = kq.loai; cntPd.tu = ky.tu; cntPd.den = ky.den;
  var html = '<div class="card" style="padding:12px"><b>HĐ ' + h(hd.bill_no || hd.name) + '</b><div>' + h(hd.ten_ncc) + '</div>' +
    '<div style="font-size:23px;font-weight:800">' + cntPdTien(hd.con_no) + '</div><div style="font-size:13px;color:#5a6070">Còn nợ · ' + ngayNgan(hd.ngay) + '</div>' +
    (hd.noi_dung ? '<div style="font-size:13px;color:#5a6070;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(hd.noi_dung) + '</div>' : '') + '</div>';
  (kq.phieu || []).forEach(function (p) {
    var tt = p.docstatus === 0 ? 'Nháp' : (p.docstatus === 2 ? 'Đã hủy' : p.trang_thai);
    html += '<div class="card" style="padding:12px"><div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><b>' + h(p.name) + '</b>' + cntPdChip(tt) + '</div>' +
      '<div style="font-size:13px">Bù ' + cntPdTien(p.tong_bu) + ' · kỳ ' + ngayNgan(p.tu) + ' đến ' + ngayNgan(p.den) + (p.but_toan ? ' · bút toán ' + h(p.but_toan) : '') + '</div>' +
      (p.ly_do ? '<div style="font-size:13px;color:#b42318">' + h(p.ly_do) + '</div>' : '') +
      (p.docstatus === 0 && kq.quyen.xac_nhan ? '<button class="btn" data-cntpdxn="' + h(p.name) + '">Xác nhận và ghi sổ</button>' : '') +
      (p.docstatus === 0 && !kq.quyen.xac_nhan ? '<div style="font-size:13px;color:#5a6070">Chờ kế toán trưởng xác nhận.</div>' : '') + '</div>';
  });
  var hang = function (nhan, ma, ds, chon, giai) {
    return '<div style="font-size:13px;color:#5a6070;margin:10px 2px 4px"><b>' + nhan + '</b> · ' + giai + '</div><div class="chips" style="padding:0 2px">' +
      ds.map(function (x) { return '<div class="chip' + (x.k === chon ? ' on' : '') + '" style="' + CNT_PD_CHIP + '" data-cntpd' + ma + '="' + h(x.k) + '">' + h(x.ten) + '</div>'; }).join('') + '</div>';
  };
  /* Kỳ trên hoá đơn trùng một tháng thì chỉ giữ một chip (tô đậm một chỗ). */
  var kyDs = [];
  kq.ky_ds.forEach(function (x) {
    var k = x.tu + '|' + x.den;
    if (kyDs.some(function (y) { return y.k === k; })) return;
    kyDs.push({k: k, ten: x.ten === 'Kỳ trên hoá đơn' ? (ngayNgan(x.tu).slice(0, 5) + ' đến ' + ngayNgan(x.den).slice(0, 5)) : x.ten});
  });
  html += hang('Đối tác', 'dt', kq.doi_tac_ds, kq.doi_tac, kq.doi_tac ? 'máy nhận ra theo nhà cung cấp, đổi nếu sai' : 'chọn đối tác đã giữ phí');
  html += hang('Loại phí', 'loai', kq.loai_ds, kq.loai, kq.loai === 'ky' ? 'phí không gắn đơn như quảng cáo' : 'hoa hồng, phí thẻ của từng đơn');
  html += hang('Kỳ', 'ky', kyDs, ky.tu + '|' + ky.den, 'từ ' + ngayNgan(ky.tu) + ' đến ' + ngayNgan(ky.den) + ' (' + h(ky.doan) + ')');
  if (kq.so_dong !== undefined) {
    html += '<div class="card" style="padding:12px;margin-top:12px"><b>Theo đối soát</b>' +
      '<div style="display:flex;justify-content:space-between"><span>Phí đối tác đã giữ</span><b>' + cntPdTien(kq.tong_doi_soat) + '</b></div>' +
      '<div style="font-size:13px;color:#5a6070">' + kq.so_dong + ' dòng, ' + kq.so_nguon + ' báo cáo' + (kq.nguon_chua_xn ? ', ' + kq.nguon_chua_xn + ' báo cáo chưa xác nhận đối soát' : '') + '</div>' +
      (kq.da_bu_truoc ? '<div style="display:flex;justify-content:space-between"><span>Đã bù cho hoá đơn khác</span><span>' + cntPdTien(kq.da_bu_truoc) + '</span></div>' : '') +
      '<div style="display:flex;justify-content:space-between;margin-top:4px"><span>Số sẽ bù cho hoá đơn này</span><b>' + cntPdTien(kq.can_bu) + '</b></div>' +
      (Math.abs(kq.lech) >= 1 ? '<div style="font-size:13px;color:#93370d;margin-top:4px">Hoá đơn còn ' + cntPdTien(kq.lech) + ' không có trong đối soát của kỳ: kiểm lại kỳ, loại phí hoặc hỏi đối tác. Phần này giữ nguyên dư nợ.</div>' : '') + '</div>';
  }
  if (kq.ly_do) html += '<div class="card" style="padding:12px;background:#fef3f2;font-size:13.5px;color:#b42318">' + h(kq.ly_do) + '</div>';
  if ((kq.dinh_khoan || []).length) {
    html += '<div class="card" style="padding:12px"><b>Bút toán khi ghi sổ</b>' + kq.dinh_khoan.map(function (d) {
      return '<div style="display:flex;justify-content:space-between;gap:8px;font-size:13.5px;margin-top:4px"><span style="min-width:0;overflow-wrap:anywhere">' +
        d.ve + ' ' + h(d.tk) + (d.doi ? ' · ' + h(d.doi) : '') + '</span><b style="flex:none">' + cntPdTien(d.so) + '</b></div>';
    }).join('') + '<div style="font-size:12.5px;color:#5a6070;margin-top:6px">Không chuyển tiền. Kế toán trưởng xác nhận mới ghi sổ.</div></div>';
  }
  var nhan = kq.quyen.xac_nhan ? 'Lập phiếu và ghi sổ' : 'Lập phiếu, gửi kế toán trưởng';
  var b = frame('Cấn trừ phí đối tác', html, {footer: '<button class="btn' + (kq.lap_duoc ? '' : ' gh') + '" id="cntPdLap"' + (kq.lap_duoc ? '' : ' disabled') + '>' + nhan + '</button>'});
  /* Chip đang chọn nằm khuất bên phải (OnePay, Payoo...) thì cuộn hàng chip tới nó. */
  b.querySelectorAll('.chip.on').forEach(function (c) { c.parentNode.scrollLeft = Math.max(0, c.offsetLeft - 16); });
  b.onclick = async function (e) {
    var c = e.target.closest('[data-cntpddt]');
    if (c) { cntPd.doi_tac = c.getAttribute('data-cntpddt'); return go(scrCntPhiDt, true); }
    c = e.target.closest('[data-cntpdloai]');
    if (c) { cntPd.loai = c.getAttribute('data-cntpdloai'); return go(scrCntPhiDt, true); }
    c = e.target.closest('[data-cntpdky]');
    if (c) { var k = c.getAttribute('data-cntpdky').split('|'); cntPd.tu = k[0]; cntPd.den = k[1]; return go(scrCntPhiDt, true); }
    c = e.target.closest('[data-cntpdxn]');
    if (c) return cntPdXacNhan(c.getAttribute('data-cntpdxn'));
  };
  var nut = document.getElementById('cntPdLap');
  if (nut && kq.lap_duoc) nut.onclick = async function () {
    if (!await confirmSheet(nhan + '?', 'Bù ' + cntPdTien(kq.can_bu) + ' phí ' + (kq.doi_tac_ds.filter(function (x) { return x.k === kq.doi_tac; })[0] || {}).ten +
      ' đã giữ trong kỳ ' + ngayNgan(ky.tu) + ' đến ' + ngayNgan(ky.den) + ' vào hoá đơn ' + (hd.bill_no || hd.name) + '.\n\nBấm là xác nhận đã kiểm phí này đúng là đối tác đã trừ khi chuyển tiền. Không chuyển tiền.', nhan)) return;
    busy(true);
    try {
      var x = await api('vagabond.can_tru_phi.lap', Object.assign({}, cntPd));
      if (kq.quyen.xac_nhan) { busy(false); return cntPdXacNhan(x.name, true); }
      toast('Đã lập ' + x.name + '. Chờ kế toán trưởng xác nhận.', 4000);
    } catch (er) { busy(false); return baoTin(errMsg(er)); }
    busy(false); go(scrCntPhiDt, true);
  };
}
async function cntPdXacNhan(ten, khongHoi) {
  if (!khongHoi && !await confirmSheet('Xác nhận phiếu ' + ten + '?', 'Máy kiểm lại phiếu rồi ghi sổ bút toán cấn trừ. Hoá đơn bán chưa có số hoá đơn điện tử thì phiếu chờ, tự ghi sổ khi đủ.', 'Xác nhận và ghi sổ')) return;
  busy(true);
  try {
    var x = await api('vagabond.can_tru_phi.xac_nhan', {ten: ten});
    toast(x.but_toan ? 'Đã ghi sổ ' + x.but_toan + '. Dư hoá đơn phí đã giảm.' : (x.trang_thai + (x.ly_do ? ': ' + x.ly_do : '')), 6000);
  } catch (er) { busy(false); return baoTin(errMsg(er)); }
  busy(false); go(scrCntPhiDt, true);
}

/* UNC gắn vào khoản đã chi, không dùng ảnh thay cho chứng từ thanh toán. */
async function cntCanTru(r) {
  /* v549: hóa đơn trả trước khi lên ERP (Printeco 04/04/2026) không có phiếu
     chi nào trên ERP để cấn. Bản v548 rơi về hướng dẫn, anh Việt bấm thấy
     "chẳng ra cái gì". Nay luôn có lối "Đã trả trước khi lên ERP". */
  var lap = cntCoQuyenLapTruocErp();
  if (!hsCoQuyenCanCoc()) return lap ? cntMoTruocErp(r) : cntHuongDan();
  if (hsCocLan) return hsThuLaiCanCoc(function () {go(scrNoPhaiTra,true);});
  if(r.currency !== 'VND' || r.account_currency !== 'VND') return cntXuLy(r);
  var ds;
  try {ds=await api('vagabond.cong_no_ncc.khoan_da_tra',{hoa_don:r.name});}
  catch(e){return baoTin(e.message || 'Chưa đọc được khoản đã trả. Tải lại rồi thử.');}
  /* v673 (chị Dung 18/11/2026): hoá đơn phí của Grab, Shopee, OnePay... treo
     331 dù tiệm không chuyển tiền, vì đối tác đã giữ phí khi chuyển tiền bán. */
  var phiDt = r.phi_doi_tac && cntCoQuyenPhiDt() ? [{value:'__phi_dt',label:'Phí đối tác đã giữ lại',phu:'Grab, Shopee, Xanh SM, OnePay, Payoo, Shinhan: cấn theo đối soát'}] : [];
  if (!ds.rows.length && !phiDt.length) return cntMoTruocErp(r);
  sheet('Chọn khoản đã trả',ds.rows.map(function(p){return {value:p.name,label:p.name+' · còn '+money(p.con_coc)+' đ',phu:ngayNgan(p.ngay)+' · '+p.unc.length+' UNC'};})
    .concat(phiDt).concat([{value:'__truoc_erp',label:'Đã trả trước khi lên ERP',phu:'Không có phiếu chi trên ERP'}]),'',function(x){
    if (x.value === '__phi_dt') return cntMoPhiDt(r);
    if (x.value === '__truoc_erp') return cntMoTruocErp(r);
    var pe=ds.rows.filter(function(p){return p.name===x.value;})[0];
    go(function(){cntManCan(r,ds,pe);});
  },true);
}
function cntManCan(r,ds,pe) {
  var id='cntunc', opt={nhan:'📎 Đính UNC',goi_y:'UNC của khoản đã trả, không phải yêu cầu chuyển thêm tiền.'};
  tdkNap(id,[]);
  var html='<div class="card" style="padding:12px"><b>HĐ '+h(r.bill_no || r.name)+'</b><div>'+h(r.supplier_name)+'</div><div>Khoản đã trả: '+h(pe.name)+'</div><div>Còn có thể cấn '+money(Math.min(Number(ds.con_no),Number(pe.con_coc)))+' đ</div></div>'+
    '<div class="card" style="padding:12px"><label for="cntSoTien">Số tiền cấn</label><input class="tin" style="width:100%;font-size:20px" id="cntSoTien" type="text" data-oso="1" inputmode="decimal" min="1" value="'+Math.min(Number(ds.con_no),Number(pe.con_coc))+'">'+tdkKhoi(id,opt)+
    '<button class="btn gh" id="cntLuuUnc">Chỉ lưu UNC</button></div>'+
    '<details class="card" id="cntUncCu" style="padding:12px"><summary>UNC đã đính: '+pe.unc.length+'</summary>'+pe.unc.map(function(u){return '<p><a target="_blank" rel="noopener" href="'+h(u)+'">Xem UNC</a></p>';}).join('')+'</details>';
  var b=frame('Cấn trừ công nợ',html,{footer:'<button class="btn" id="cntXacNhanCan">Xác nhận cấn, không chuyển tiền</button>'});
  tdkNoi(b,id,opt);
  var dang=false;
  async function luu(){
    var urls=tdkDs(id).map(function(x){return typeof x==='string'?x:x.url;}).filter(Boolean);
    if(!urls.length)return false;
    var k=await api('vagabond.cong_no_ncc.luu_unc',{hoa_don:r.name,payment_entry:pe.name,unc:JSON.stringify(urls)});
    pe.unc=pe.unc.concat(urls.filter(function(u){return pe.unc.indexOf(u)<0;}));
    tdkNap(id,[]);tdkVeLai(id,opt);
    b.querySelector('#cntUncCu').innerHTML='<summary>UNC đã đính: '+pe.unc.length+'</summary>'+pe.unc.map(function(u){return '<p><a target="_blank" rel="noopener" href="'+h(u)+'">Xem UNC</a></p>';}).join('');
    toast('Đã lưu '+k.so_unc+' UNC.',3000);return true;
  }
  b.querySelector('#cntLuuUnc').onclick=async function(){
    if(dang)return;dang=true;
    try{if(!await luu())baoTin('Chọn UNC trước khi lưu.');}
    catch(e){baoTin(e.message || 'Chưa lưu được UNC.');}finally{dang=false;}
  };
  document.getElementById('cntXacNhanCan').onclick=async function(){
    if(dang)return;
    var tien=Number(b.querySelector('#cntSoTien').value);
    if(!Number.isFinite(tien)||tien<=0||tien>Math.min(Number(ds.con_no),Number(pe.con_coc)))return baoTin('Nhập số tiền lớn hơn 0, không vượt dư hóa đơn và khoản đã trả.');
    dang=true;
    try {
      await luu();
      await hsChonCanCoc(ds.ncc,[{hoa_don:r.name,so_tien:tien}],function(){go(scrNoPhaiTra,true);},ds,pe.name);
    } catch(e){baoTin(e.message || 'Chưa nhận được kết quả; kiểm lần cấn trước khi thử lại.');}
    finally {dang=false;}
  };
}

/* v549: khoản đã trả TRƯỚC KHI LÊN ERP. Ghi Nợ 331 đúng hóa đơn / Có tài
   khoản tạm chờ xử lý đầu kỳ (anh Việt chốt 01/10/2026), không đụng ngân
   hàng vì tiền đã ra trước khi lên ERP. Thu mua lập kèm UNC, kế toán duyệt
   mới ghi sổ; kế toán tự lập thì ghi sổ luôn.
   v552 (chị Dung 02/10/2026): vế Có mặc định 11211 tiền gửi MB Bank, kế toán
   chọn lại vế Có ngay trong hộp Duyệt ghi sổ. Anh Việt 02/10: "nhiều nút
   quá", nên đây là chỗ DUY NHẤT duyệt và chọn tài khoản cho loại này. */
function cntCoQuyenLapTruocErp() {
  return ['Purchase User','Purchase Manager','Accounts User','Accounts Manager','AP Kiểm soát (FIN)','System Manager']
    .some(function (v) { return hasRole(v); });
}
/* "2026-10-01 15:00:12.3" -> "01/10/2026 15:00"; rỗng -> "-". */
function cntLucGui(t) {
  var p = String(t || '').split(' ');
  return p[0] ? ngayNgan(p[0]) + (p[1] ? ' ' + p[1].slice(0, 5) : '') : '-';
}
function cntDongCho(r, keToan) {
  var cho = r.cho_duyet || [];
  if (!cho.length) return '';
  return cho.map(function (c) {
    /* Codex #403 vòng 3: kế toán duyệt ngay ở đây nên hiện đủ bằng chứng.
       Vòng 4: ngày theo dd/mm/yyyy; tóm tắt tối đa hai dòng cắt gọn để nút
       Duyệt/Từ chối luôn trong màn đầu; ghi chú dài và đủ UNC để dưới nút.
       Vòng 5: tóm tắt bị cắt trên máy hẹp nên phần mở rộng luôn có và nhắc
       lại đủ ngày trả, người gửi, lúc gửi; mọi dòng trong đó tự xuống dòng
       (overflow-wrap) vì .card có overflow:hidden, chuỗi dài không dấu cách
       như số UNC sẽ bị cắt mất nếu không ngắt. Đo trên Chromium thật 390px. */
    var uncs = c.unc || [];
    var link = function (u, i) { return '<a target="_blank" rel="noopener" href="' + h(u) + '">Xem UNC ' + (i + 1) + '</a>'; };
    var mot = 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis';
    var ngat = 'overflow-wrap:anywhere';
    var dong1 = 'Đã trả ngày ' + ngayNgan(c.ngay_tra) + ' · gửi bởi ' + h(c.nguoi_gui || '?') + ' lúc ' + cntLucGui(c.luc_gui);
    var chiTiet = '<details style="font-size:12.5px;margin-top:6px"><summary style="min-height:44px;line-height:44px;cursor:pointer">Xem đủ chi tiết, ghi chú và UNC</summary>' +
      '<div style="' + ngat + '">' + dong1 + '</div>' +
      (c.dien_giai ? '<div style="white-space:pre-wrap;' + ngat + '">' + h(c.dien_giai) + '</div>' : '') +
      '<div style="' + ngat + '">' + (uncs.length ? uncs.map(link).join(' · ') : '<b>Chưa có UNC</b>') + '</div></details>';
    return '<div class="card" style="padding:8px 10px;margin:8px 0;background:#fff7e6"><div style="font-size:13px">Chờ kế toán duyệt: <b>' +
      money(c.so_tien) + ' đ</b> đã trả trước ERP · ' + h(c.je) + '</div>' +
      '<div style="font-size:12.5px;color:#5a6070;margin:4px 0"><div style="' + mot + '">' + dong1 + '</div><div style="' + mot + '">' +
      (uncs.length ? link(uncs[0], 0) + (uncs.length > 1 ? ' và ' + (uncs.length - 1) + ' UNC khác' : '') : '<b>Chưa có UNC</b>') +
      (c.dien_giai ? ' · ' + h(c.dien_giai) : '') + '</div></div>' +
      (c.tk_co ? '<div style="font-size:12.5px;color:#5a6070;margin:0 0 4px;' + ngat + '">Nợ 331 / Có <b>' + h(c.tk_co) + '</b></div>' : '') +
      (keToan ? '<button class="btn" data-cntduyet="' + h(c.je) + '" data-cntco="' + h(c.tk_co_ma || '') + '">Duyệt ghi sổ</button>' : '') +
      (coQuyenMua() ? '<button class="btn gh" data-cntbo="' + h(c.je) + '">' + (keToan ? 'Từ chối' : 'Rút lại') + '</button>' : '') + chiTiet + '</div>';
  }).join('');
}
var cntTkCoChon = [];
async function cntDuyetTruocErp(je, tkCo) {
  /* Một hộp: chọn tài khoản vế Có là duyệt luôn. Tài khoản đang có trên bút
     toán được tô sẵn; bấm Thôi thì không làm gì. */
  var ds = (cntTkCoChon || []).map(function (x) { return {k: x.ma, nhan: x.ten, icon: x.ma === tkCo ? '✅' : '🏦'}; });
  if (tkCo && !ds.some(function (x) { return x.k === tkCo; })) ds.unshift({k: tkCo, nhan: tkCo, icon: '✅'});
  var chon = await hoiChon('Duyệt ghi sổ ' + je, 'Ghi Nợ 331 hóa đơn / Có tài khoản nào? Chọn một dòng là ghi sổ luôn. Không chuyển tiền.', ds, tkCo || null);
  if (!chon) return;
  busy(true);
  try { await api('vagabond.cong_no_ncc.duyet_truoc_erp', {je: je, tk_co: chon}); toast('Đã ghi sổ ' + je + '. Dư hóa đơn đã giảm.', 4000); }
  catch (e) { busy(false); return baoTin(e.message || 'Chưa duyệt được. Tải lại rồi thử.'); }
  busy(false); go(scrNoPhaiTra, true);
}
async function cntBoTruocErp(je) {
  if (!await confirmSheet('Bỏ bút toán nháp', 'Bỏ ' + je + '? Hóa đơn giữ nguyên dư nợ.', 'Bỏ', true)) return;
  busy(true);
  try { await api('vagabond.cong_no_ncc.bo_truoc_erp', {je: je}); toast('Đã bỏ ' + je + '.', 3000); }
  catch (e) { busy(false); return baoTin(e.message || 'Chưa bỏ được. Tải lại rồi thử.'); }
  busy(false); go(scrNoPhaiTra, true);
}
function cntMoTruocErp(r) {
  if (r.currency !== 'VND' || r.account_currency !== 'VND') return cntXuLy(r);
  go(function () { return scrCntTruocErp(r.name); });
}
/* Codex #403: màn có bản nháp tự lưu (48-ban-soan-do.js, loại tra_truoc_erp).
   Trạng thái nằm ở cntTe để bản nháp giữ được MÃ LẦN: tải lại trang sau khi
   mất phản hồi vẫn gửi cùng mã, máy chủ nhận ra lần cũ, không ghi hai lần. */
var cntTe = null;
async function scrCntTruocErp(hoaDon) {
  if (!cntTe || cntTe.hoa_don !== hoaDon) cntTe = {hoa_don: hoaDon, maLan: sinhMaLanNhan().replace(/^LN-/, 'TE-'), tep: []};
  frame('Đã trả trước khi lên ERP', '<div class="emp">Đang đọc hóa đơn...</div>');
  var tt;
  try { tt = await api('vagabond.cong_no_ncc.xem_truoc_erp', {hoa_don: hoaDon}); }
  catch (e) {
    var l = frame('Đã trả trước khi lên ERP', '<div class="card">' + h(e.message || 'Chưa mở được.') + '<button class="btn" id="cntTeLai">Tải lại</button></div>');
    l.querySelector('#cntTeLai').onclick = function () { go(function () { return scrCntTruocErp(hoaDon); }, true); };
    return;
  }
  var id = 'cnttruoc', opt = {nhan: '📎 Đính UNC / phiếu chi', goi_y: 'Chứng từ của lần trả trước khi lên ERP.'};
  var conCan = Math.max(0, Number(tt.con_no) - Number(tt.dang_cho || 0));
  tdkNap(id, cntTe.tep || []);
  var html = '<div class="card" style="padding:12px"><b>HĐ ' + h(tt.bill_no || tt.hoa_don) + '</b><div>' + h(tt.ten_ncc) + '</div>' +
    '<div>Còn nợ ' + money(tt.con_no) + ' đ' + (tt.dang_cho ? ' · đang chờ duyệt ' + money(tt.dang_cho) + ' đ' : '') + '</div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:6px">Dùng cho khoản đã trả nhà cung cấp TRƯỚC khi lên ERP. Máy ghi Nợ 331 hóa đơn này / Có ' + h(tt.tk_co || tt.tk_tam) + '. Không chuyển tiền; kế toán sửa được vế Có trước khi ghi sổ.</div></div>' +
    '<div class="card" style="padding:12px"><label for="cntTeTien">Số tiền đã trả</label><input class="tin" style="width:100%;font-size:20px" id="cntTeTien" type="text" data-oso="1" inputmode="decimal" min="1" value="' + conCan + '">' +
    '<label for="cntTeNgay" style="display:block;margin-top:10px">Ngày đã trả</label><input class="tin" style="width:100%" id="cntTeNgay" type="date">' +
    '<label for="cntTeGhiChu" style="display:block;margin-top:10px">Ghi chú (tài khoản đã trả, số UNC...)</label><input class="tin" style="width:100%" id="cntTeGhiChu">' +
    tdkKhoi(id, opt) + '</div>';
  var b = frame('Đã trả trước khi lên ERP', html, {footer: '<button class="btn" id="cntTeGui">' + (tt.ke_toan ? 'Ghi sổ cấn trừ' : 'Gửi kế toán duyệt') + '</button>'});
  tdkNoi(b, id, opt);
  var dang = false;
  document.getElementById('cntTeGui').onclick = async function () {
    if (dang) return;
    var tien = Number(b.querySelector('#cntTeTien').value), ngay = b.querySelector('#cntTeNgay').value;
    var urls = tdkDs(id).map(function (x) { return typeof x === 'string' ? x : x.url; }).filter(Boolean);
    if (!Number.isFinite(tien) || tien <= 0 || tien > conCan) return baoTin('Nhập số tiền lớn hơn 0, không vượt ' + money(conCan) + ' đ còn có thể cấn.');
    if (!ngay) return baoTin('Chọn ngày đã trả cho nhà cung cấp.');
    if (!urls.length && !tt.ke_toan) return baoTin('Đính UNC hoặc phiếu chi để kế toán duyệt.');
    if (!await confirmSheet(tt.ke_toan ? 'Ghi sổ cấn trừ' : 'Gửi kế toán duyệt',
      money(tien) + ' đ cho HĐ ' + (tt.bill_no || tt.hoa_don) + ', đã trả ngày ' + ngay + '.\nNợ 331 / Có ' + (tt.tk_co || tt.tk_tam) + '. Không chuyển tiền.',
      tt.ke_toan ? 'Ghi sổ' : 'Gửi')) return;
    dang = true; busy(true);
    try {
      var k = await api('vagabond.cong_no_ncc.lap_truoc_erp', {hoa_don: tt.hoa_don, so_tien: tien, ngay_tra: ngay,
        unc: JSON.stringify(urls), ghi_chu: b.querySelector('#cntTeGhiChu').value, ma_lan: cntTe.maLan});
      busy(false);
      cntTe = null;
      toast(k.da_ghi_so ? 'Đã ghi sổ ' + k.je + '. Dư hóa đơn đã giảm.' : 'Đã gửi ' + k.je + ' chờ kế toán duyệt.', 5000);
      go(scrNoPhaiTra, true);
    } catch (e) { busy(false); baoTin(e.message || 'Chưa nhận được kết quả. Bấm lại: máy nhận ra lần gửi cũ, không ghi hai lần.'); }
    finally { dang = false; }
  };
}

/* ---------------- Hoa don ban ra ---------------- */
async function scrHdBan() {
  frame('Hoá đơn bán ra', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc hoá đơn...</div></div>');
  var kq;
  try { kq = await api('vagabond.ke_toan.ds_hoa_don_ban', { so_ngay: ktBanNgay, quay: ktBanQuay, tu_khoa: ktBanTim, nhom: ktBanNhom }); }
  catch (e) {
    frame('Hoá đơn bán ra', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  var ds = kq.hd || [];
  (kq.diem_ds || []).forEach(function (d) { TEN_DIEM_BAN[d.ma] = d.ten; });

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">HOÁ ĐƠN BÁN RA · ' + ngayNgan(kq.tu) + ' - ' + ngayNgan(kq.den) + '</div>' +
    '<div style="font-size:24px;font-weight:800">' + money(kq.tong) + ' đ</div>' +
    '<div style="font-size:12.5px;color:#6b7280">' + money(kq.tong_dong) + ' hoá đơn · đang xem ' + money(ds.length) +
    (kq.con_thu ? ' · còn phải thu ' + money(kq.con_thu) + ' đ' : '') + '</div>' +
    mkNhacCat(kq.bi_cat, 'hoá đơn') + '</div>';

  var hDiem = kmHangChip(
    /* v689: chip điểm bán lấy từ danh mục điểm bán trên máy chủ, thêm điểm là có chip. */
    [['', 'Mọi điểm bán']].concat((kq.diem_ds || []).map(function (d) { return [d.ma, d.ten]; }))
      .map(function (q) { return posChipNut('data-ktbquay="' + q[0] + '"', q[1], ktBanQuay === q[0]); }).join(''));
  html += locGonThe([{ ten: 'Trạng thái', tap: ktBanNhom, html: mkChipNhom(kq.nhom, kq.dem, ktBanNhom, 'data-ktbnhom') }, { ten: 'Điểm bán', tap: ktBanQuay, html: hDiem },
    { ten: 'Khoảng ngày', ngay: 1, html: mkChipNgay([[7, '7 ngày'], [30, '30 ngày'], [90, '3 tháng'], [365, '1 năm']], ktBanNgay, 'data-ktbngay') }]);
  html += mkOTim('ktBanTim', ktBanTim, 'Tìm theo mã phiếu, tên khách, số hoá đơn điện tử...');

  html += mkBangHd(ds, 'ban');
  var b = frame('Hoá đơn bán ra', html);
  b.onclick = function (e) {
    var t = e.target.closest('[data-ktbnhom]');
    if (t) { ktBanNhom = t.getAttribute('data-ktbnhom'); return go(scrHdBan, true); }
    t = e.target.closest('[data-ktbngay]');
    if (t) { ktBanNgay = parseInt(t.getAttribute('data-ktbngay'), 10); return go(scrHdBan, true); }
    t = e.target.closest('[data-ktbquay]');
    if (t) { ktBanQuay = t.getAttribute('data-ktbquay'); return go(scrHdBan, true); }
    t = e.target.closest('[data-hdb]');
    if (t) return go(function () { return scrDsView(t.getAttribute('data-hdb'), true); });
  };
  var o = document.getElementById('ktBanTim');
  if (o) o.onchange = function () { ktBanTim = o.value; go(scrHdBan, true); };
}

/* v689: tên điểm bán theo danh mục máy chủ trả về cùng danh sách hoá đơn. */
var TEN_DIEM_BAN = {};

function mkBangHd(ds, loai) {
  if (!ds.length) return '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div><div>Không có hoá đơn nào ở nhóm này.</div></div></div>';
  return '<div class="lst">' + ds.map(function (d) {
    if (loai === 'ban') {
      return '<div class="shi" data-hdb="' + h(d.name) + '" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(d.khach || 'Khách lẻ') + '</b>' +
        '<div style="font-size:12px;color:#98a2b3">' + h(d.name) + ' · ' + ngayNgan(d.posting_date) +
        ' · ' + h(TEN_DIEM_BAN[d.diem] || d.diem) + '</div>' +
        '<div style="font-size:12px;color:#6b7280;margin-top:3px">' +
        (d.custom_hddt_so ? 'HĐ ' + h(d.custom_hddt_so) + ' · ' + h(d.custom_hddt_trang_thai || '') : '<span style="color:#b45309">chưa xuất hoá đơn điện tử</span>') +
        (d.vgb_pt_thanh_toan ? ' · ' + h(d.vgb_pt_thanh_toan) : '') +
        (d.docstatus === 0 && !d.vgb_huy ? ' · <b style="color:#b45309">còn nháp</b>' : '') +
        (d.docstatus === 2 || d.vgb_huy ? ' · <b style="color:#b3261e">🚫 đã huỷ</b>' : '') +
        (d.vgb_huy && d.vgb_huy_ly_do ? ' <span style="color:#b3261e">(' + h(d.vgb_huy_ly_do) + ')</span>' : '') +
        (d.da_sua ? ' · <b style="color:#92400e">✏️ đã sửa</b>' : '') +
        /* v550: trang thai kho, cung bang chu voi moi man (49-tru-kho-bu.js). */
        (tkChip(d) ? ' · <b style="color:' + tkChip(d)[1] + '">' + tkChip(d)[2] + '</b>' : '') + '</div>' +
        /* Nguoi ban ngay tren dong danh sach. Anh Viet chot 02/09/2026:
           moi man hoa don phai thay duoc ai ban to nay. May chu tra ve TEN
           chu khong tra dia chi thu, xem `vagabond/ten_nguoi.py`. */
        '<div style="font-size:12px;color:#0f766e;margin-top:2px">Người bán: <b>' +
        (d.nguoi_ban_may || !d.nguoi_ban_ten
          ? '<span style="color:#b45309">chưa gán</span>'
          : h(d.nguoi_ban_ten)) + '</b>' +
        (d.vgb_huy && d.vgb_huy_boi_ten
          ? ' · <span style="color:#b3261e">huỷ bởi ' + h(d.vgb_huy_boi_ten) + '</span>' : '') +
        '</div></div>' +
        '<div style="text-align:right;white-space:nowrap"><b>' + money(d.grand_total) + '</b>' +
        (d.docstatus === 1 && d.outstanding_amount > 0 ? '<div style="font-size:11.5px;color:#b3261e">còn ' + money(d.outstanding_amount) + '</div>' : '') +
        '</div></div>';
    }
    return '<div class="shi" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(d.supplier_name || d.supplier) + '</b>' +
      '<div style="font-size:12px;color:#98a2b3">' + h(d.name) + ' · ' + ngayNgan(d.posting_date) +
      (d.bill_no ? ' · số ' + h(d.bill_no) : '') + '</div>' +
      '<div style="font-size:12px;color:#6b7280;margin-top:3px">' +
      (d.vgb_huy ? '<b style="color:#b3261e">🚫 đã huỷ' + (d.vgb_huy_ly_do ? ' (' + h(d.vgb_huy_ly_do) + ')' : '') + '</b>'
        : d.docstatus === 0 ? '<b style="color:#b45309">còn nháp</b>'
        : d.docstatus === 2 ? '<b style="color:#b3261e">đã huỷ</b>'
          : d.outstanding_amount > 0
            ? (d.tre_ngay ? '<b style="color:#b3261e">quá hạn ' + d.tre_ngay + ' ngày</b>' : 'hạn trả ' + ngayNgan(d.due_date || ''))
            : '<span style="color:#0f766e">đã trả xong</span>') +
      (d.da_sua ? ' · <b style="color:#92400e">✏️ đã sửa</b>' : '') + '</div>' + hdTepNhan(d) + '</div>' +
      '<div style="text-align:right;white-space:nowrap"><b>' + money(d.grand_total) + '</b>' +
      (d.docstatus === 1 && d.outstanding_amount > 0 ? '<div style="font-size:11.5px;color:#b3261e">còn ' + money(d.outstanding_amount) + '</div>' : '') +
      '</div></div>';
  }).join('') + '</div>';
}

/* v654 (anh Việt 13/11/2026, HDM-26-11-00195): nhãn XML, PDF theo TỆP THẬT đang
   đính (hoá đơn mua hoặc hoá đơn M-Invoice nối với nó), bấm là mở tệp. Thiếu
   tệp thì nói lý do máy biết (chưa thấy thư, chưa khớp, nhiều tờ trùng...). */
function hdTepNhan(d) {
  if (d.tep_xml === undefined && d.tep_pdf === undefined) return '';
  var nut = function (url, chu) {
    return url
      ? '<a href="' + h(url) + '" target="_blank" rel="noopener" data-hdtep="1" style="display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:10px;background:#ecfdf3;color:#067647;font-weight:700;font-size:13px;text-decoration:none;border:1px solid #abefc6">📄 ' + chu + '</a>'
      : '<span style="display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:#f2f4f7;color:#667085;font-size:13px">Chưa có ' + chu + '</span>';
  };
  var ky = hdChuKy(d);
  return '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">' + nut(d.tep_xml, 'XML') + nut(d.tep_pdf, 'PDF') + ky.chip + ky.nut + '</div>' +
    (ky.giai ? '<div style="font-size:13px;color:' + ky.mauGiai + ';margin-top:4px;line-height:1.45;white-space:normal">' + h(ky.giai) + '</div>' : '') +
    (d.tep_ly_do && !(d.tep_xml && d.tep_pdf) ? '<div style="font-size:13px;color:#b45309;margin-top:4px;line-height:1.45;white-space:normal">' + h(d.tep_ly_do) + '</div>' : '');
}

/* v768 (kế toán 10/12/2026): chip Chữ ký CQT theo ô máy đọc từ XML (chu_ky_cqt.py).
   Chữ chip ngắn, câu giải thích nằm dòng dưới. Hoá đơn không mã và máy tính
   tiền theo luật không có chữ ký CQT: chip xanh, không báo thiếu. Chưa đủ thì
   có nút tải XML từ M-Invoice ngay, không chờ nhịp 15 phút. */
function hdChuKy(d) {
  if (d.vgb_chu_ky_cqt === undefined) return { chip: '', nut: '', giai: '' };
  var HD_CHU_KY = {
    'Có chữ ký CQT': { chu: '🏛️ Có ký CQT', nen: '#ecfdf3', mau: '#067647', vien: '#abefc6', giai: '' },
    'Máy tính tiền, có mã CQT': { chu: '🏛️ Máy tính tiền', nen: '#ecfdf3', mau: '#067647', vien: '#abefc6',
      giai: 'Hoá đơn máy tính tiền: có mã CQT, luật không yêu cầu chữ ký CQT.' },
    'Không mã, không cần ký CQT': { chu: '🏛️ HĐ không mã', nen: '#ecfdf3', mau: '#067647', vien: '#abefc6',
      giai: 'Hoá đơn không mã (ký hiệu K): luật không có chữ ký CQT, vẫn hợp lệ.' },
    'Thiếu chữ ký CQT': { chu: '⚠️ Thiếu ký CQT', nen: '#fef3f2', mau: '#b42318', vien: '#fecdca',
      giai: 'XML có mà thiếu mã hoặc chữ ký CQT. Bấm Tải XML, hoặc xin nhà cung cấp bản XML đã có mã CQT.', loi: 1 },
    'Chưa có XML': { chu: '⏳ Chưa có XML', nen: '#fffaeb', mau: '#b54708', vien: '#fedf89',
      giai: 'Chưa có XML nên chưa có chữ ký CQT. Máy tự tải từ M-Invoice 15 phút một lần, hoặc bấm Tải XML.', loi: 1 }
  };
  var k = HD_CHU_KY[d.vgb_chu_ky_cqt] || { chu: 'Chưa kiểm ký', nen: '#f2f4f7', mau: '#475467', vien: '#eaecf0',
    giai: d.custom_minvoice_id ? 'Máy chưa kiểm chữ ký CQT của hoá đơn này, sẽ kiểm trong 15 phút tới.' : '', loi: 1 };
  /* Chưa có XML mà nhãn XML xám đã nói điều đó: không lặp thêm một chip cùng chữ. */
  var lap = d.vgb_chu_ky_cqt === 'Chưa có XML' && !d.tep_xml;
  var chip = lap ? '' : '<span style="display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:' + k.nen +
    ';color:' + k.mau + ';font-weight:700;font-size:13px;border:1px solid ' + k.vien + '">' + h(k.chu) + '</span>';
  var nut = !d.chi_doc && k.loi && d.custom_minvoice_id && d.docstatus !== 2
    ? '<button class="btn" data-hdxml="' + h(d.name) + '" style="width:auto;min-height:44px;padding:0 16px;font-size:13px;background:#fff;color:#344054;border:1px solid #d0d5dd">Tải XML</button>'
    : '';
  return { chip: chip, nut: nut, giai: k.giai, mauGiai: k.loi ? '#b54708' : '#475467' };
}

/* Đầu màn Hoá đơn mua vào: tình trạng đọc hộp thư hoá đơn, hai nút cho kế toán trưởng. */
function hdHopThu(ht) {
  if (!ht || !ht.quyen) return '';
  return '<div class="card" style="padding:12px 14px">' +
    '<div style="font-size:13px;color:#475467;line-height:1.5">Hộp thư <b>' + h(ht.dia_chi || 'hoadon@') + '</b>: ' +
    (ht.luc ? 'đọc lần cuối ' + h(String(ht.luc).slice(11, 16) + ' ' + ngayNgan(String(ht.luc).slice(0, 10))) : 'chưa đọc lần nào') +
    (ht.con ? ' · còn ' + money(ht.con) + ' thư chưa đọc (máy đọc thư mới nhất trước)' : '') + '</div>' +
    '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">' +
    '<button class="btn" data-hdthu="doc" style="min-height:44px;font-size:14px">Đọc hộp thư ngay</button>' +
    '<button class="btn" data-hdthu="quet" style="min-height:44px;font-size:14px;background:#fff;color:#344054;border:1px solid #d0d5dd">Quét lại thư cũ</button>' +
    '<label style="display:inline-flex;align-items:center;gap:6px;font-size:13px;color:#475467">từ ngày <input type="date" id="hdQuetTu" value="' +
    new Date().toISOString().slice(0, 8) + '01" style="min-height:44px;font-size:14px;padding:0 8px;border:1px solid #d0d5dd;border-radius:10px"></label>' +
    '</div><div style="font-size:12.5px;color:#667085;margin-top:6px">Quét lại thư cũ: máy đọc lại thư từ ngày anh chị chọn và chỉ bổ sung tệp còn thiếu, không tạo hoá đơn hay tệp trùng.</div></div>';
}

/* ---------------- Hoa don mua vao ---------------- */
async function scrHdMua() {
  if (qvChan('HDMUA')) return;
  frame('Hoá đơn mua vào', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc hoá đơn...</div></div>');
  var kq;
  try { kq = await api('vagabond.ke_toan.ds_hoa_don_mua', { so_ngay: ktMuaNgay, tu_khoa: ktMuaTim, nhom: ktMuaNhom }); }
  catch (e) {
    frame('Hoá đơn mua vào', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  var ds = kq.hd || [];

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">HOÁ ĐƠN MUA VÀO · ' + ngayNgan(kq.tu) + ' - ' + ngayNgan(kq.den) + '</div>' +
    '<div style="font-size:24px;font-weight:800">' + money(kq.tong) + ' đ</div>' +
    '<div style="font-size:12.5px;color:#6b7280">' + money(kq.tong_dong) + ' hoá đơn · đang xem ' + money(ds.length) +
    (kq.con_no ? ' · còn nợ ' + money(kq.con_no) + ' đ' : '') + '</div>' +
    mkNhacCat(kq.bi_cat, 'hoá đơn') + '</div>';

  html += locGonThe([{ ten: 'Trạng thái', tap: ktMuaNhom, html: mkChipNhom(kq.nhom, kq.dem, ktMuaNhom, 'data-ktmnhom') },
    { ten: 'Khoảng ngày', ngay: 1, html: mkChipNgay([[30, '30 ngày'], [60, '60 ngày'], [180, '6 tháng'], [365, '1 năm']], ktMuaNgay, 'data-ktmngay') }]);
  html += mkOTim('ktMuaTim', ktMuaTim, 'Tìm theo mã phiếu, tên nhà cung cấp, số hoá đơn...');
  html += hdHopThu(kq.hop_thu);
  html += mkBangHd(ds, 'mua');

  var b = frame('Hoá đơn mua vào', html);
  b.onclick = async function (e) {
    if (e.target.closest('[data-hdtep]')) return;
    var x = e.target.closest('[data-hdxml]');
    if (x) {
      busy(true);
      try {
        var kx = await api('vagabond.chu_ky_cqt.tai_xml', { ten: x.getAttribute('data-hdxml') });
        busy(false);
        if (kx && kx.loi) { baoTin(kx.loi); return; }
        toast('Chữ ký CQT: ' + ((kx && kx.tt) || ''), 4000);
      } catch (err) { busy(false); baoTin((err && err.message) || 'Chưa tải được XML, bấm lại sau một phút.'); return; }
      return go(scrHdMua, true);
    }
    var q = e.target.closest('[data-hdthu]');
    if (q) {
      var loai = q.getAttribute('data-hdthu');
      var tu = '';
      if (loai === 'quet') {
        tu = (document.getElementById('hdQuetTu') || {}).value || '';
        if (!tu) { baoTin('Chọn ngày bắt đầu quét lại rồi bấm lại.'); return; }
      }
      busy(true);
      try {
        var k = loai === 'doc' ? await api('vagabond.hoa_don_thu.doc_ngay', {})
          : await api('vagabond.hoa_don_thu.quet_lai', { tu_ngay: tu });
        busy(false);
        toast(loai === 'doc' ? ('Đã đọc ' + money((k && k.so_thu) || 0) + ' thư, khớp thêm ' + money((k && k.khop_them) || 0) + ' hoá đơn.')
          : ('Lượt đọc tới sẽ quét lại thư từ ' + ngayNgan(tu) + '.'), 5000);
      } catch (err) { busy(false); baoTin((err && err.message) || 'Chưa làm được, bấm lại sau một phút.'); return; }
      return go(scrHdMua, true);
    }
    var t = e.target.closest('[data-ktmnhom]');
    if (t) { ktMuaNhom = t.getAttribute('data-ktmnhom'); return go(scrHdMua, true); }
    t = e.target.closest('[data-ktmngay]');
    if (t) { ktMuaNgay = parseInt(t.getAttribute('data-ktmngay'), 10); return go(scrHdMua, true); }
  };
  var o = document.getElementById('ktMuaTim');
  if (o) o.onchange = function () { ktMuaTim = o.value; go(scrHdMua, true); };
}




/* ================= Đề nghị chi nội bộ =================

Anh Việt 19/08/2026: nút này nằm trong phân hệ Đặt hàng và MỌI nhân viên
đều thấy, vì mua chai nước mắm hay bình gas là việc của bạn bếp bạn quầy
chứ không riêng thu mua. Lập xong thì Uyên và chuỗi duyệt xử tiếp.

Màn cố ý ngắn: sáu ô bắt buộc, phần còn lại chỉ hiện khi cần. Bạn đứng
trong bếp cầm điện thoại một tay thì mỗi ô thừa là một lần bỏ dở. */
var DNC_THUONG = 'Thưởng nhân viên';
var dncDm = null, dncForm = null, dncMoTu = {}, dncTamUng = null;

/* Một khoản chi rỗng. Mỗi khoản mang một `id` riêng chứ không dựa vào vị trí
   trong mảng: xoá khoản thứ hai giữa lúc đang gõ khoản thứ tư thì mọi chỉ số
   sau đó lùi một bậc, và ô đang gõ dở bị gán sang khoản khác. */
var dncIdSau = 1;
function dncKhoanMoi() {
  return {
    id: 'k' + (dncIdSau++), noi_dung: '', so_tien: '', phan_loai: '',
    loai_chung_tu: '', so_hoa_don: '', ngay_hoa_don: '', mst: '',
    ten_ban: '', dia_chi_ban: '', ghi_chu: '', tep: []
  };
}

/* Mã ô tải tệp của một khoản chi. Lấy theo id của khoản chứ không theo số
   thứ tự: xoá khoản giữa bảng thì số thứ tự nhảy, mà tệp thì không được
   nhảy theo. */
function dncOTep(k) { return 'dnc-' + k.id; }

function dncMoi() {
  return {
    loai_nghiep_vu: 'Chi phí', ngay_can_tt: ngayCong(today(), 3), dien_giai: '',
    hinh_thuc: 'Hoàn tiền cho nhân viên', nha_cung_cap: '', phuong_thuc: 'Chuyển khoản',
    ten_tk: '', so_tk: '', ngan_hang: '', thuoc_tam_ung: '',
    ngay_su_kien: '', nguoi: [],
    cac_khoan: [dncKhoanMoi()]
  };
}

/* Tra hai cờ của một loại chứng từ. Đọc từ DANH MỤC máy chủ gửi về, không so
   chuỗi với chữ "Hoá đơn VAT": đổi tên một dòng danh mục thì ba ô hoá đơn
   không được phép im lặng biến mất. */
function dncCoCT(ten) {
  return dncMoTu[(ten || '').trim()] || { la_hoa_don_vat: 0, bat_buoc_tep: 0 };
}

function dncTong(f) {
  /* Đọc qua soTien: giá trị trong ô nay có dấu chấm ("2.000.000"), đọc
     thẳng bằng Number là ra NaN và phiếu lưu xuống số 0 mà không báo gì. */
  if (f && f.loai_nghiep_vu === DNC_THUONG) f = { cac_khoan: f.nguoi };
  return ((f && f.cac_khoan) || []).reduce(function (t, k) {
    return t + soTien(k.so_tien);
  }, 0);
}

async function scrDeNghiChi() {
  frame('Đề nghị chi', '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  if (!dncDm) {
    try { dncDm = await api('vagabond.de_nghi_chi.danh_muc', {}); }
    catch (e) {
      frame('Đề nghị chi', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
      return;
    }
    dncMoTu = {};
    ((dncDm && dncDm.loai_chung_tu) || []).forEach(function (x) { dncMoTu[x.ten] = x; });
  }
  if (!dncForm) dncForm = dncMoi();
  /* Bản nháp lưu giữa lúc máy đang đọc: đọc lại, không để dòng "đang đọc" đứng mãi. */
  (dncForm.cac_khoan || []).forEach(function (k) { if (k.may && k.may.dang) { k.may = null; k.da_doc = {}; } });
  var ds = { ds: [] };
  try { ds = await api('vagabond.de_nghi_chi.danh_sach', { so_dong: 30 }); } catch (e2) { }
  dncVe(ds.ds || []);
}

/* Đọc mọi ô đang hiện trên màn về lại đối tượng. Gọi trước MỌI lần vẽ lại,
   nếu không thì chữ người ta vừa gõ bay mất khi bấm một cái chip. */
function dncDoc() {
  var f = dncForm;
  var g = function (id) { var o = document.getElementById(id); return o ? o.value : null; };
  (f.nguoi || []).forEach(function (n, i) {
    var v = g('dnt_tien_' + i);
    if (v !== null) n.so_tien = v;
  });
  ['ngay_can_tt', 'dien_giai', 'ngay_su_kien', 'ten_tk', 'so_tk'].forEach(function (k) {
    var v = g('dnc_' + k);
    if (v !== null) f[k] = v;
  });
  (f.cac_khoan || []).forEach(function (k) {
    ['noi_dung', 'so_tien', 'so_hoa_don', 'ngay_hoa_don', 'mst', 'ten_ban', 'dia_chi_ban', 'ghi_chu'].forEach(function (o) {
      var v = g('dnk_' + o + '_' + k.id);
      if (v !== null) k[o] = v;
    });
    /* Tệp không nằm trong ô input nào nên không đọc bằng g(). Lấy thẳng từ
       kho của ô tải tệp, là nơi duy nhất biết tệp nào đã lên máy chủ. */
    k.tep = tdkDs(dncOTep(k));
  });
  return f;
}

/* Cập nhật con số tổng NGAY trên màn, không vẽ lại cả trang.
   Vẽ lại cả trang mỗi lần gõ một chữ số thì ô đang gõ mất con trỏ. */
function dncHuongDuyet(f, nguong) {
  var tong = dncTong(f), nv = f.loai_nghiep_vu || 'Chi phí';
  /* v871: Duyệt chi trước chỉ kế toán duyệt (anh Việt chốt 16/12/2026). */
  if (nv === DNC_THUONG) return (dncDm && dncDm.gui_la_duyet ? 'Bạn gửi là đã duyệt.' : 'Giám đốc duyệt một lần.') +
    ' Duyệt xong tiền vào cột Tiền thưởng của kỳ lương, không chuyển riêng.';
  if (nv === 'Duyệt chi trước') return 'Chỉ kế toán duyệt. Duyệt xong máy soạn hồ sơ chi, kế toán chuyển tiền rồi nối hoá đơn khi về.';
  if (nv === 'Chi phí' && tong > 500000) return 'Trên 500.000 đ: lập YCPS rồi thanh toán qua phiếu chi APP.';
  if (nv === 'Tạm ứng') return (tong > 500000 ? 'Cần YCPS hợp lệ. ' : '') +
    (tong >= nguong ? 'Tạm ứng này cần giám đốc duyệt thêm một cấp.' : 'Tạm ứng đi từ mua hàng sang kế toán.');
  if (nv === 'Hoàn ứng') return 'Hoàn ứng đi từ mua hàng sang kế toán.' +
    (tong > 500000 ? ' Trên 500.000 đ cần YCPS kế thừa từ tạm ứng đã chi.' : '');
  return 'Phiếu đi từ mua hàng sang kế toán.';
}

function dncNhayTong() {
  var f = dncDoc();
  var o = document.getElementById('dncTongSo');
  if (o) o.textContent = money(dncTong(f)) + ' đ';
  var c = document.getElementById('dncTongCanh');
  if (c) {
    var nguong = (dncDm && dncDm.nguong_giam_doc) || 2000000;
    c.textContent = dncHuongDuyet(f, nguong);
  }
}

/* Một khoản chi = một Thẻ. Cố ý KHÔNG dùng lưới: mười cột trên màn điện
   thoại thì chữ bị cắt hoặc phải cuộn ngang, mà bạn bếp cầm máy một tay. */
function dncTheKhoan(k, i, tong) {
  var ct = dncCoCT(k.loai_chung_tu);
  var o = function (id, nhan, gtri, kieu, gy) {
    /* kieu 'tien' = ô tiền: KHÔNG dùng type="number" được, vì trình duyệt
       coi "2.000.000" là không hợp lệ và trả về chuỗi rỗng. Dùng text cộng
       inputmode numeric thì bàn phím số vẫn bật mà giá trị vẫn đọc được. */
    var laTien = kieu === 'tien';
    return '<div style="flex:1;min-width:0">' +
      '<div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">' + h(nhan) + '</div>' +
      '<input class="tin' + (laTien ? ' tien' : '') + '" id="dnk_' + id + '_' + k.id + '"' +
      (laTien ? ' inputmode="numeric"' : (kieu ? ' type="' + kieu + '"' : '')) +
      (kieu === 'number' ? ' inputmode="numeric"' : '') +
      (gy ? ' placeholder="' + h(gy) + '"' : '') +
      ' value="' + h(laTien ? tienChuoi(gtri) : (gtri || '')) + '"></div>';
  };
  var html = '<div class="card" data-kid="' + h(k.id) + '" style="padding:12px 14px;margin-bottom:10px;border:1.5px solid #e5e7eb">' +
    '<div style="display:flex;align-items:center;gap:8px;margin-bottom:9px">' +
    '<span style="flex:none;background:#0f766e;color:#fff;border-radius:999px;width:24px;height:24px;' +
    'display:flex;align-items:center;justify-content:center;font-size:12.5px;font-weight:800">' + i + '</span>' +
    '<b style="flex:1;font-size:13.5px;color:#0f172a">Khoản chi ' + i + '</b>' +
    (tong > 1
      ? '<button class="dncXoa" data-kid="' + h(k.id) + '" style="flex:none;border:1.5px solid #fecaca;background:#fef2f2;' +
        'color:#b3261e;border-radius:8px;padding:5px 11px;font-size:12px;font-weight:700">Xoá</button>'
      : '') +
    '</div>';

  html += '<input class="tin" id="dnk_noi_dung_' + k.id + '" placeholder="Mua gì, chi cho việc gì" value="' +
    h(k.noi_dung || '') + '" style="margin-bottom:8px">';
  html += '<div style="display:flex;gap:8px;margin-bottom:9px">' + o('so_tien', 'Số tiền (đ)', k.so_tien, 'tien') + '</div>';

  html += '<button class="dncPl" data-kid="' + h(k.id) + '" style="width:100%;text-align:left;border:1.5px solid ' +
    (k.phan_loai ? '#0f766e' : '#e5e7eb') + ';background:#fff;border-radius:11px;padding:11px 13px;font-size:14px;' +
    'color:' + (k.phan_loai ? '#0f172a' : '#9ca3af') + ';font-weight:' + (k.phan_loai ? '600' : '400') + ';margin-bottom:8px">' +
    (k.phan_loai ? h(k.phan_loai) : 'Chọn phân loại chi phí') + '</button>';

  if (dncForm && dncForm.loai_nghiep_vu === 'Duyệt chi trước') {
    html += '<div style="font-size:12px;color:#6b7280;line-height:1.55">Chưa cần chứng từ: hoá đơn về sau kế toán nối vào hồ sơ chi. Có ảnh màn nạp tiền thì đính thêm bên dưới.</div>';
  } else
  html += '<button class="dncCt" data-kid="' + h(k.id) + '" style="width:100%;text-align:left;border:1.5px solid ' +
    (k.loai_chung_tu ? '#0f766e' : '#e5e7eb') + ';background:#fff;border-radius:11px;padding:11px 13px;font-size:14px;' +
    'color:' + (k.loai_chung_tu ? '#0f172a' : '#9ca3af') + ';font-weight:' + (k.loai_chung_tu ? '600' : '400') + '">' +
    (k.loai_chung_tu ? h(k.loai_chung_tu) : 'Chọn loại chứng từ đính kèm') + '</button>';

  /* Ô đính kèm của RIÊNG khoản này. Đặt ngay dưới nút chọn loại chứng từ vì
     đó là nơi người lập vừa nói mình có tờ gì trong tay - hỏi ảnh ngay lúc đó
     là đúng nhịp nghĩ. Loại chứng từ mang cờ "bắt buộc tệp" thì viền đổi đỏ
     khi chưa có tệp nào. */
  tdkNap(dncOTep(k), k.tep || []);
  var thieuTep = ct.bat_buoc_tep && !(k.tep || []).length;
  html += '<div style="margin-top:10px;padding-top:10px;border-top:1px dashed #e5e7eb' +
    (thieuTep ? ';border-left:3px solid #dc2626;padding-left:9px;margin-left:-9px' : '') + '">' +
    tdkKhoi(dncOTep(k), {
      style: 'margin:0',
      tieu_de: 'CHỨNG TỪ VÀ HÀNG HOÁ CỦA KHOẢN NÀY' + (ct.bat_buoc_tep ? ' · BẮT BUỘC' : ''),
      nhan: '📎 Chụp hoặc chọn tệp',
      goi_y: (ct.bat_buoc_tep
        ? 'Loại chứng từ này bắt buộc có tệp thì mới gửi duyệt được. '
        : '') +
        'Đính được nhiều tệp một lượt, cả ảnh lẫn PDF. Ảnh tự thu nhỏ ngay trên máy anh chị trước khi gửi.'
    }) + '</div>';

  html += '<div id="dncMay_' + h(k.id) + '" aria-live="polite">' + dncMayChu(k) + '</div>';

  /* Ba ô hoá đơn chỉ hiện khi loại chứng từ mang CỜ hoá đơn VAT. */
  if (ct.la_hoa_don_vat) {
    html += '<div style="margin-top:10px;padding-top:10px;border-top:1px dashed #e5e7eb">' +
      '<div style="font-size:11.5px;color:#0f766e;font-weight:800;margin-bottom:7px">THÔNG TIN HOÁ ĐƠN VAT</div>' +
      '<div style="display:flex;gap:8px;margin-bottom:8px">' +
      o('so_hoa_don', 'Số hoá đơn', k.so_hoa_don) +
      o('ngay_hoa_don', 'Ngày hoá đơn', k.ngay_hoa_don, 'date') + '</div>' +
      '<div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Mã số thuế người bán</div>' +
      '<input class="tin dncMst" id="dnk_mst_' + k.id + '" data-kid="' + h(k.id) + '" data-khong-ngan="mã số thuế" inputmode="numeric" ' +
      'placeholder="Gõ xong bấm ra ngoài, máy tự tra tên" value="' + h(k.mst || '') + '">' +
      '<div id="dncMstNhac_' + k.id + '" style="font-size:11.5px;color:#98a2b3;margin-top:5px;line-height:1.55">' +
      'Máy tra tên và địa chỉ công ty từ cổng thông tin. Tra không ra thì anh chị gõ tay, vẫn lưu được.</div>' +
      '<input class="tin" id="dnk_ten_ban_' + k.id + '" placeholder="Tên người bán" value="' +
      h(k.ten_ban || '') + '" style="margin-top:8px">' +
      '<input class="tin" id="dnk_dia_chi_ban_' + k.id + '" placeholder="Địa chỉ người bán" value="' +
      h(k.dia_chi_ban || '') + '" style="margin-top:8px">' +
      '</div>';
  }
  return html + '</div>';
}

/* ---------- v1041: máy đọc bill, điền sẵn ô còn trống ----------
   Ô người lập đã gõ thì giữ nguyên. Đọc hỏng thì chỉ hiện một dòng, vẫn gõ tay như cũ. */
function dncMayChu(k) {
  var m = k.may;
  if (!m) return '';
  var nen = 'font-size:13px;line-height:1.6;margin-top:8px;color:';
  if (m.dang) return '<div style="' + nen + '#4a5061">Máy đang đọc chứng từ...</div>';
  if (!m.ok) return '<div style="' + nen + '#4a5061">' + h(m.loi || 'Máy đọc chưa ra.') + ' Gõ tay các ô bên trên.</div>';
  var khac = m.tien && soTien(k.so_tien) > 0 && soTien(k.so_tien) !== m.tien;
  if (khac) return '<div style="' + nen + '#92400e">Bill ghi <b>' + money(m.tien) + ' đ</b>, khác số tiền đang nhập. Kiểm lại trước khi gửi.</div>';
  if (m.loai !== 'bill' && m.loai !== 'hoa_don') return '<div style="' + nen + '#92400e">Ảnh này không giống bill hay hoá đơn. Có bill thì đính thêm để được duyệt nhanh.</div>';
  return '<div style="' + nen + '#065f46">Máy đã đọc chứng từ và điền ô còn trống. Xem lại rồi gửi.</div>';
}

/* Ô chứng từ gợi ý theo loại giấy máy đọc được. Chỉ chọn loại có thật trong danh mục máy chủ gửi về. */
function dncLoaiCt(m) {
  var ds = (dncDm && dncDm.loai_chung_tu) || [];
  var vat = m.loai === 'hoa_don' && m.so && m.mst;
  var x = ds.filter(function (y) { return vat ? y.la_hoa_don_vat : y.ten === 'Hoá đơn bán lẻ'; })[0];
  return x ? x.ten : '';
}

function dncDienBill(k, m, url) {
  /* Nhớ ô nào do máy điền, từ ảnh nào, để gỡ ảnh thì bỏ đúng ô đó. */
  k.may_dien = k.may_dien || {};
  var dien = function (o, v) { if (v && !String(k[o] || '').trim()) { k[o] = v; k.may_dien[o] = { v: v, url: url }; } };
  if (m.loai !== 'bill' && m.loai !== 'hoa_don') return;
  if (!(soTien(k.so_tien) > 0) && m.tien) { k.so_tien = ''; dien('so_tien', tienChuoi(m.tien)); }
  dien('noi_dung', m.noi_dung);
  dien('phan_loai', m.phan_loai);
  dien('loai_chung_tu', dncLoaiCt(m));
  if (dncCoCT(k.loai_chung_tu).la_hoa_don_vat) {
    dien('so_hoa_don', m.so); dien('ngay_hoa_don', m.ngay); dien('mst', m.mst); dien('ten_ban', m.ban);
  }
}

/* Gỡ ảnh bill thì bỏ điều máy đã điền từ ảnh đó rồi điền lại theo bill còn lại. Ô người lập đã sửa thì giữ.
   Trả true nếu có bỏ. */
function dncBoBill(k) {
  var con = function (u) { return (k.tep || []).some(function (x) { return x.url === u; }); };
  Object.keys(k.da_doc || {}).forEach(function (u) { if (!con(u)) delete k.da_doc[u]; });
  var mat = Object.keys(k.bill || {}).filter(function (u) { return !con(u); });
  if (!mat.length) {
    if (k.may && !k.may.dang && !(k.tep || []).length) k.may = null;
    return false;
  }
  mat.forEach(function (u) { delete k.bill[u]; });
  Object.keys(k.may_dien || {}).forEach(function (o) {
    var x = k.may_dien[o];
    if (con(x.url)) return;
    if (k[o] === x.v) k[o] = '';
    delete k.may_dien[o];
  });
  var ds = Object.keys(k.bill);
  ds.forEach(function (u) { dncDienBill(k, k.bill[u], u); });
  if (!(k.may && k.may.dang)) k.may = dncBillCuoi(k);
  return true;
}

function dncBillCuoi(k) {
  var ds = Object.keys(k.bill || {});
  return ds.length ? k.bill[ds[ds.length - 1]] : null;
}

async function dncDocBill(k, lichSu) {
  var f = dncForm, loai = f.loai_nghiep_vu;
  if (loai !== 'Chi phí' && loai !== 'Hoàn ứng') return;
  if (dncBoBill(k)) dncVe(lichSu);
  k.da_doc = k.da_doc || {};
  if (k.may && k.may.dang) return;   /* lượt đang đọc xong sẽ tự đọc tiếp tệp sau */
  var t = (k.tep || []).filter(function (x) { return !k.da_doc[x.url]; })[0];
  if (!t) return;
  k.da_doc[t.url] = 1;
  k.may = { dang: 1 };
  /* Người lập có thể đã xoá khoản, gửi phiếu, sang màn khác trong lúc máy đọc: khi đó bỏ kết quả. */
  var con = function () {
    return dncForm === f && f.cac_khoan.indexOf(k) >= 0 && !!document.getElementById('dncMay_' + k.id);
  };
  var ve = function () { var o = document.getElementById('dncMay_' + k.id); if (o) o.innerHTML = dncMayChu(k); };
  ve();
  var m;
  try { m = await api('vagabond.ttnb_may_soat.doc_bill', { url: t.url }); }
  catch (e) { m = { ok: 0, loi: 'Máy đọc chưa ra.' }; }
  if (!con()) return;
  dncDoc();
  if (!(k.tep || []).some(function (x) { return x.url === t.url; })) {
    /* Ảnh đã bị gỡ trong lúc máy đọc: bỏ kết quả, đọc tiếp ảnh còn lại. */
    k.may = dncBillCuoi(k);
    ve();
    return dncDocBill(k, lichSu);
  }
  /* Ảnh thứ hai là ảnh món đồ thì không xoá điều máy đã đọc từ bill trước đó. */
  k.may = m || { ok: 0 };
  if (k.may.ok && (m.loai === 'bill' || m.loai === 'hoa_don')) {
    k.bill = k.bill || {};
    k.bill[t.url] = m;
    dncDienBill(k, m, t.url);
  } else k.may = dncBillCuoi(k) || k.may;
  /* Đang gõ dở thì ghi thẳng vào ô, chờ rời ô mới vẽ lại, để không mất con trỏ và bàn phím. */
  ['noi_dung', 'so_tien'].forEach(function (o) {
    var n = document.getElementById('dnk_' + o + '_' + k.id);
    if (n) n.value = k[o] || '';
  });
  ve();
  dncNhayTong();
  var a = document.activeElement;
  if (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && a.type !== 'file') {
    a.addEventListener('blur', function () {
      setTimeout(function () { if (con()) { dncDoc(); dncVe(lichSu); } }, 250);
    }, { once: true });
  } else dncVe(lichSu);
  dncDocBill(k, lichSu);
}

/* ---------- v1041: loại Thưởng nhân viên (anh Việt chọn 25/12/2026, trong màn Đề nghị chi đang có) ----------
   Không chuyển lẻ: duyệt xong thì vào cột Tiền thưởng của tệp tính lương. */
function dncVeThuong(lichSu, chip) {
  var f = dncForm, dm = dncDm || {};
  f.nguoi = f.nguoi || [];   /* bản nháp lưu trên máy từ trước v1041 chưa có ô này */
  var ds = f.nguoi;
  var html = chip('Loại nghiệp vụ', dm.loai_nghiep_vu, 'loai_nghiep_vu') +
    '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.65;color:#374151">' +
    'Thưởng sự kiện, thưởng thêm cho nhiều người trong <b>một phiếu</b>. Không cần ảnh, không qua Mua hàng. ' +
    'Tiền được cộng vào kỳ lương.</div>' +
    '<div class="sec">Sự kiện</div><div class="card" style="padding:12px 14px">' +
    '<label for="dnc_dien_giai" style="display:block;font-size:13px;color:#4a5061;margin-bottom:4px">Thưởng cho việc gì</label>' +
    '<input class="tin" id="dnc_dien_giai" maxlength="120" placeholder="Ví dụ: phục vụ tiệc 24/12" value="' + h(f.dien_giai) + '" style="margin-bottom:10px">' +
    '<label for="dnc_ngay_su_kien" style="display:block;font-size:13px;color:#4a5061;margin-bottom:4px">Ngày sự kiện</label>' +
    '<input class="tin" id="dnc_ngay_su_kien" type="date" value="' + h(f.ngay_su_kien) + '"></div>' +
    '<div class="sec">Người được thưởng · ' + ds.length + '</div>' +
    '<button class="btn gh" id="dntChon" style="margin:0 0 10px;width:100%">' + (ds.length ? 'Thêm, bớt người' : 'Chọn người được thưởng') + '</button>';
  if (ds.length) {
    html += (ds.length > 1 ? '<button class="btn gh" id="dntDeu" style="margin:0 0 10px;width:100%">Cùng một số tiền cho mọi người</button>' : '') +
      '<div class="card">' + ds.map(function (n, i) {
        return '<div style="padding:10px 14px;border-bottom:1px solid #f2f4f7"><div style="display:flex;gap:10px;align-items:center">' +
          '<label for="dnt_tien_' + i + '" style="flex:1;min-width:0"><b style="font-size:14px">' + h(n.ten) + '</b>' +
          '<div style="font-size:13px;color:#4a5061">' + h(n.bo_phan || '') + '</div></label>' +
          '<input class="tin tien" id="dnt_tien_' + i + '" inputmode="numeric" placeholder="Số tiền" value="' + h(tienChuoi(n.so_tien)) +
          '" style="flex:none;width:140px;margin:0"></div>' +
          ((n.da_thuong || []).length ? '<div style="font-size:13px;color:#92400e;line-height:1.5;margin-top:5px">Đã có thưởng cùng ngày ở ' +
            h(n.da_thuong.join(', ')) + '</div>' : '') + '</div>';
      }).join('') + '</div>';
  }
  html += '<div class="card" style="padding:13px 14px;background:#f0fdfa;border:1.5px solid #99f6e4;margin-bottom:10px">' +
    '<div style="display:flex;align-items:baseline;gap:10px"><div style="flex:1;font-size:13.5px;font-weight:700;color:#0f766e">Tổng tiền thưởng</div>' +
    '<div id="dncTongSo" style="font-size:20px;font-weight:800;color:#0f766e">' + money(dncTong(f)) + ' đ</div></div>' +
    '<div id="dncTongCanh" style="font-size:13px;color:#0f766e;margin-top:5px;line-height:1.55">' + h(dncHuongDuyet(f)) + '</div></div>';
  var b = frame('Đề nghị chi', html, {
    footer: '<div style="display:flex;gap:8px"><button class="btn" id="dntGui" style="margin:0;flex:2">' +
      (dm.gui_la_duyet ? 'Duyệt, cộng vào lương' : 'Gửi giám đốc duyệt') + '</button>' +
      '<button class="btn gh" id="dntNhap" style="margin:0;flex:1">Lưu nháp</button></div>'
  });
  b.querySelectorAll('[data-dnc]').forEach(function (n) {
    n.onclick = function () {
      dncDoc();
      dncForm.loai_nghiep_vu = n.getAttribute('data-dnc').split('|')[1];
      dncVe(lichSu);
    };
  });
  b.querySelectorAll('input[id^="dnt_tien_"]').forEach(function (n) { n.oninput = dncNhayTong; });
  var oNgay = document.getElementById('dnc_ngay_su_kien');
  oNgay.onchange = async function () {
    /* Đổi ngày thì đọc lại ai đã có thưởng ngày đó cho những người đã chọn. */
    dncDoc();
    if (!f.ngay_su_kien || !f.nguoi.length) return;
    var ngay = f.ngay_su_kien, r;
    try { r = await api('vagabond.ttnb_thuong.nguoi_lam', { ngay: ngay }); } catch (e) { return; }
    if (dncForm !== f || f.ngay_su_kien !== ngay || !document.getElementById('dntGui')) return;
    dncDoc();
    var da = {};
    (r.ds || []).forEach(function (x) { da[x.nv] = x.da_thuong; });
    f.nguoi.forEach(function (n) { n.da_thuong = da[n.nv] || []; });
    dncVe(lichSu);
  };
  document.getElementById('dntChon').onclick = async function () {
    dncDoc();
    if (!f.ngay_su_kien) return baoTin('Chọn ngày sự kiện trước, máy sẽ tích sẵn người có chấm công ngày đó.');
    busy(true);
    var r;
    try { r = await api('vagabond.ttnb_thuong.nguoi_lam', { ngay: f.ngay_su_kien }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa đọc được danh sách nhân viên.'); }
    busy(false);
    var tat = (r.ds || []).slice().sort(function (x, y) { return y.co_cong - x.co_cong; });
    var co = f.nguoi.map(function (n) { return n.nv; });
    var chon = await hoiChonNhieu('Người được thưởng', 'Máy tích sẵn người có chấm công ngày sự kiện. Bỏ tích ai không nhận.', tat.map(function (x) {
      return { k: x.nv, nhan: x.ten, mo_ta: [x.bo_phan, x.co_cong ? 'Có chấm công' : 'Không chấm công ngày này',
        x.da_thuong.length ? 'Đã có thưởng ngày này' : ''].filter(Boolean).join(' · ') };
    }), co.length ? co : tat.filter(function (x) { return x.co_cong; }).map(function (x) { return x.nv; }), 'Chọn');
    if (!chon) return;
    f.nguoi = chon.map(function (nv) {
      var cu = f.nguoi.filter(function (n) { return n.nv === nv; })[0];
      var x = tat.filter(function (y) { return y.nv === nv; })[0];
      return { nv: nv, ten: x.ten, bo_phan: x.bo_phan, da_thuong: x.da_thuong, so_tien: cu ? cu.so_tien : '' };
    });
    dncVe(lichSu);
  };
  var nDeu = document.getElementById('dntDeu');
  if (nDeu) nDeu.onclick = async function () {
    dncDoc();
    var v = await hoiChu('Số tiền mỗi người', 'Áp cho cả ' + f.nguoi.length + ' người, sửa riêng từng người sau vẫn được.', '', { kieu: 'number', goi_y: '100.000', don_vi: 'đ' });
    if (!v || !(soTien(v) > 0)) return;
    f.nguoi.forEach(function (n) { n.so_tien = tienChuoi(soTien(v)); });
    dncVe(lichSu);
  };
  var gui = async function (that) {
    dncDoc();
    var thieu = [];
    if (!(f.dien_giai || '').trim()) thieu.push('Thưởng cho việc gì');
    if (!f.ngay_su_kien) thieu.push('Ngày sự kiện');
    if (!f.nguoi.length) thieu.push('Người được thưởng');
    f.nguoi.forEach(function (n) { if (!(soTien(n.so_tien) > 0)) thieu.push(n.ten + ': chưa có số tiền'); });
    if (thieu.length) return baoTin(thieu.join('\n'), 'Còn thiếu');
    if (that && dm.gui_la_duyet && !await hoiCo('Duyệt thưởng', 'Cộng ' + money(dncTong(f)) + ' đ cho ' + f.nguoi.length + ' người vào kỳ lương?', 'Duyệt')) return;
    busy(true);
    try {
      var r = await api('vagabond.de_nghi_chi.tao', { du_lieu: JSON.stringify({ loai_nghiep_vu: DNC_THUONG, dien_giai: f.dien_giai.trim(),
        ngay_su_kien: f.ngay_su_kien, cac_khoan: f.nguoi.map(function (n) { return { nhan_vien: n.nv, noi_dung: n.ten, so_tien: soTien(n.so_tien) }; }) }), gui_luon: that ? 1 : 0 });
      busy(false);
      dncForm = dncMoi();
      toast('Đã lập phiếu ' + r.ma + ' · ' + r.nhan_trang_thai, 4000);
      go(function () { return ttnbCt(r.ma); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không lập được phiếu'); }
  };
  document.getElementById('dntGui').onclick = function () { gui(1); };
  document.getElementById('dntNhap').onclick = function () { gui(0); };
}

function dncVe(lichSu) {
  var f = dncForm, dm = dncDm || {};
  var nguong = dm.nguong_giam_doc || 2000000;
  var chip = function (ten, ds, dang) {
    return '<div class="sec">' + ten + '</div><div class="card" style="padding:10px 12px">' +
      kmHangChip((ds || []).map(function (x) {
        return posChipNut('data-dnc="' + h(dang) + '|' + h(x) + '"', h(x), f[dang] === x);
      }).join('')) + '</div>';
  };
  var tong = dncTong(f);
  var khoan = f.cac_khoan || [];

  /* v871: Duyệt chi trước có thẻ giải thích riêng, không nói trần 500.000 đ. */
  if (f.loai_nghiep_vu === DNC_THUONG) return dncVeThuong(lichSu, chip);
  var html = f.loai_nghiep_vu === 'Duyệt chi trước' ? '' : '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.65;color:#374151">' +
    'Bạn ứng tiền túi mua đồ cho tiệm, hoặc cần công ty trả thẳng cho người bán thì lập phiếu ở đây. ' +
    'Mỗi hoá đơn hoặc biên nhận một phiếu, tối đa <b>500.000 đ</b>. Nhiều dòng cùng một chứng từ được ghi chung. ' +
    'Trên mức này lập Yêu cầu mua hàng phát sinh (YCPS).</div>';

  /* v871: mẫu lặp hàng tháng (nạp ZBS, ShopeeFood, Google...). */
  html += '<div style="display:flex;gap:8px;margin:0 0 10px">' +
    '<button class="btn gh" id="dncLayMau" style="margin:0;flex:1">📋 Lấy từ mẫu</button>' +
    '<button class="btn gh" id="dncLuuMau" style="margin:0;flex:1;' + (f.luu_mau ? 'border-color:#0f766e;color:#0f766e;font-weight:800' : '') + '">' +
    (f.luu_mau ? '✓ Sẽ lưu làm mẫu' : '⭐ Lưu làm mẫu') + '</button></div>';
  if (f.tu_mau) html += '<div class="hint" style="margin:-4px 0 10px">Đang dùng mẫu "' + h(f.tu_mau) + '". Sửa số tiền tháng này rồi gửi.</div>';

  html += chip('Loại nghiệp vụ', dm.loai_nghiep_vu, 'loai_nghiep_vu');
  if (f.loai_nghiep_vu === 'Duyệt chi trước') {
    html += '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.65;color:#374151;background:#f0fdfa;border:1.5px solid #99f6e4">' +
      'Dùng khi cần công ty <b>chuyển tiền trước</b> rồi mới có hoá đơn: nạp Zalo ZBS, ShopeeFood, Google, TikTok. ' +
      'Không cần biên nhận, không giới hạn 500.000 đ. Chỉ kế toán duyệt; duyệt xong máy soạn sẵn hồ sơ chi.</div>';
  }
  if (f.loai_nghiep_vu === 'Tạm ứng') html += '<button class="btn gh" id="dncYcps">' + h(f.yeu_cau_phat_sinh || 'Chọn YCPS (bắt buộc khi trên 500.000)') + '</button>';

  /* Hoàn ứng thì phải nói rõ hoàn cho lần tạm ứng nào, nếu không thì bảng
     cấn trừ không bao giờ khớp. */
  if (f.loai_nghiep_vu === 'Hoàn ứng') {
    var tu = (dncTamUng || []).filter(function (x) { return x.ma === f.thuoc_tam_ung; })[0];
    html += '<div class="sec">Cấn trừ tạm ứng</div><div class="card" style="padding:12px 14px">' +
      '<button class="btn gh" id="dncTu" style="margin:0;width:100%;text-align:left">' +
      (f.thuoc_tam_ung ? '🔗 ' + h(f.thuoc_tam_ung) : '🔗 Chọn phiếu tạm ứng cần hoàn') + '</button>';
    if (tu) {
      html += '<div style="font-size:12.5px;color:#374151;background:#f0fdf4;border:1px solid #a7f3d0;' +
        'border-radius:9px;padding:9px 11px;margin-top:9px;line-height:1.6">' +
        'Đã ứng <b>' + money(tu.da_ung) + ' đ</b>, đã hoàn <b>' + money(tu.da_hoan_ung) + ' đ</b>. ' +
        h(tu.nhac || '') + '</div>';
    }
    if (tu && tu.ycps_can_thay) html += '<div class="hint">YCPS gốc không còn hợp lệ. Chọn YCPS thay thế trước khi gửi kế toán.</div><button class="btn gh" id="dncYcps">' + h(f.yeu_cau_phat_sinh || 'Chọn YCPS thay thế') + '</button>';
    html += '</div>';
  }

  /* ---- Bảng kê dạng Thẻ ---- */
  html += '<div class="sec">Bảng kê khoản chi · ' + khoan.length + ' khoản</div>' +
    khoan.map(function (k, i) { return dncTheKhoan(k, i + 1, khoan.length); }).join('') +
    '<button class="btn gh" id="dncThem" style="margin:0 0 10px;width:100%">+ Thêm khoản chi</button>';

  html += '<div class="card" style="padding:13px 14px;background:#f0fdfa;border:1.5px solid #99f6e4;margin-bottom:10px">' +
    '<div style="display:flex;align-items:baseline;gap:10px">' +
    '<div style="flex:1;font-size:13.5px;font-weight:700;color:#0f766e">Tổng tiền phiếu</div>' +
    '<div id="dncTongSo" style="font-size:20px;font-weight:800;color:#0f766e">' + money(tong) + ' đ</div></div>' +
    '<div id="dncTongCanh" style="font-size:11.5px;color:#0f766e;margin-top:5px;line-height:1.55">' +
    h(dncHuongDuyet(f, nguong)) + '</div></div>';

  html += '<div class="sec">Thời hạn và diễn giải</div><div class="card" style="padding:12px 14px">' +
    '<div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Cần trả trước ngày</div>' +
    '<input class="tin" id="dnc_ngay_can_tt" type="date" value="' + h(f.ngay_can_tt) + '" style="margin-bottom:8px">' +
    '<input class="tin" id="dnc_dien_giai" placeholder="Diễn giải thêm (không bắt buộc)" value="' + h(f.dien_giai) + '"></div>';

  html += chip('Ai nhận tiền', dm.hinh_thuc, 'hinh_thuc');
  if (f.hinh_thuc === 'Thanh toán cho nhà cung cấp') {
    /* v871: ô chọn có tìm thay ô gõ mã (luật E2, mã danh mục không gõ tay). */
    html += '<div class="card" style="padding:12px 14px">' +
      '<button class="btn gh" id="dncNcc" style="margin:0;width:100%;text-align:left;color:' +
      (f.nha_cung_cap ? '#0f172a' : '#9ca3af') + '">' +
      (f.nha_cung_cap ? '🏪 ' + h(f.ten_ncc || f.nha_cung_cap) : '🏪 Chọn nhà cung cấp') + '</button>' +
      '<div style="font-size:12px;color:#98a2b3;margin-top:6px;line-height:1.6">' + h(dm.nhac_ncc || '') + '</div></div>';
  }

  html += chip('Phương thức thanh toán', dm.phuong_thuc, 'phuong_thuc');
  if (f.phuong_thuc === 'Chuyển khoản') {
    html += '<div class="card" style="padding:12px 14px">' +
      '<input class="tin" id="dnc_ten_tk" placeholder="Tên chủ tài khoản" value="' + h(f.ten_tk) + '" style="margin-bottom:8px">' +
      '<input class="tin" id="dnc_so_tk" placeholder="Số tài khoản" value="' + h(f.so_tk) + '" style="margin-bottom:8px">' +
      /* Ngân hàng là NÚT mở bảng chọn có ô tìm, không phải ô gõ tự do: danh
         mục NAPAS có 581 dòng và gõ tay thì sai chính tả là tệp chuyển tiền
         MB Biz không nhận. */
      '<button class="btn gh" id="dncNh" style="margin:0;width:100%;text-align:left;color:' +
      (f.ngan_hang ? '#0f172a' : '#9ca3af') + '">' +
      (f.ngan_hang ? '🏦 ' + h(f.ngan_hang) : '🏦 Chọn ngân hàng') + '</button></div>';
  }

  if ((lichSu || []).length) {
    html += '<div class="sec">Phiếu của tôi · ' + lichSu.length + '</div><div class="card">' +
      lichSu.slice(0, 12).map(function (x) {
        return '<div style="display:flex;gap:10px;padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
          '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(x.tieu_de || x.ten_khoan_chi || x.name) + '</b>' +
          '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' + h(x.name) +
          ' · ' + h(x.ten_nguoi_tao || '') + (x.qua_han ? ' · Quá hạn thanh toán' : '') +
        (x.so_khoan > 1 ? ' · ' + x.so_khoan + ' khoản' : '') + '</div></div>' +
          '<div style="text-align:right"><b style="font-size:13.5px">' + money(x.tien != null ? x.tien : x.so_tien) + ' đ</b>' +
          '<div style="font-size:11px;font-weight:700;color:#6b7280">' + h(x.nhan_trang_thai || '') + '</div></div></div>';
      }).join('') + '</div>';
  }

  var b = frame('Đề nghị chi', html, {
    footer: '<div style="display:flex;gap:8px">' +
      '<button class="btn" id="dncGui" style="margin:0;flex:2">📤 Lập và gửi duyệt</button>' +
      '<button class="btn gh" id="dncNhap" style="margin:0;flex:1">💾 Lưu nháp</button></div>'
  });

  /* Tổng nhảy theo thời gian thực khi gõ tiền. Chỉ đổi đúng con số, không
     vẽ lại trang, để ô đang gõ không mất con trỏ. */
  b.querySelectorAll('input[id^="dnk_so_tien_"]').forEach(function (n) {
    n.oninput = dncNhayTong;
  });

  /* Nối sự kiện cho từng ô tải tệp. Phải nối SAU khi khung đã vẽ xong, và
     nối cho từng khoản một vì mỗi khoản là một ô riêng. */
  (dncForm.cac_khoan || []).forEach(function (k) {
    var ct2 = dncCoCT(k.loai_chung_tu);
    tdkNoi(b, dncOTep(k), {
      style: 'margin:0',
      tieu_de: 'CHỨNG TỪ VÀ HÀNG HOÁ CỦA KHOẢN NÀY' + (ct2.bat_buoc_tep ? ' · BẮT BUỘC' : ''),
      nhan: '📎 Chụp hoặc chọn tệp',
      goi_y: (ct2.bat_buoc_tep
        ? 'Loại chứng từ này bắt buộc có tệp thì mới gửi duyệt được. '
        : '') +
        'Đính được nhiều tệp một lượt, cả ảnh lẫn PDF. Ảnh tự thu nhỏ ngay trên máy anh chị trước khi gửi.',
      khi_doi: function () { dncDoc(); dncDocBill(k, lichSu); }
    });
  });

  /* Tra mã số thuế khi rời ô. Luôn cho sửa tay: tra không ra thì hai ô tên
     và địa chỉ vẫn gõ được như thường. */
  b.querySelectorAll('.dncMst').forEach(function (n) {
    n.onblur = function () { dncTraMst(n.getAttribute('data-kid'), n.value); };
  });

  b.addEventListener('click', function (e) {
    var t = e.target.closest('[data-dnc]');
    if (!t) return;
    var p = t.getAttribute('data-dnc').split('|');
    dncDoc();
    dncForm[p[0]] = p[1];
    if (p[0] === 'loai_nghiep_vu') {
      dncForm.yeu_cau_phat_sinh = '';
      /* Đổi loại nghiệp vụ thì bảng phân loại đổi theo, nên phải xoá lựa
         chọn cũ ở mọi khoản - giữ lại là lưu xuống một phân loại không
         thuộc loại này. */
      (dncForm.cac_khoan || []).forEach(function (k) { k.phan_loai = ''; });
      if (p[1] !== 'Hoàn ứng') dncForm.thuoc_tam_ung = '';
      if (p[1] === 'Duyệt chi trước') {
        dncForm.hinh_thuc = 'Thanh toán cho nhà cung cấp';
        dncForm.phuong_thuc = 'Chuyển khoản';
        (dncForm.cac_khoan || []).forEach(function (k) { k.loai_chung_tu = ''; k.phan_loai = 'Quảng cáo-marketing'; });
      }
    }
    dncVe(lichSu);
  });

  var nThem = document.getElementById('dncThem');
  if (nThem) nThem.onclick = function () {
    dncDoc();
    if ((dncForm.cac_khoan || []).length >= 200) {
      return baoTin('Một phiếu tối đa 200 khoản. Anh chị vui lòng tách ra làm nhiều phiếu.');
    }
    dncForm.cac_khoan.push(dncKhoanMoi());
    dncVe(lichSu);
  };

  b.querySelectorAll('.dncXoa').forEach(function (n) {
    n.onclick = async function () {
      dncDoc();
      var kid = n.getAttribute('data-kid');
      var k = (dncForm.cac_khoan || []).filter(function (x) { return x.id === kid; })[0];
      if (k && ((k.noi_dung || '').trim() || soTien(k.so_tien) > 0)) {
        if (!await hoiCo('Xoá khoản chi', 'Xoá "' + h(k.noi_dung || 'khoản này') + '" khỏi bảng kê?', 'Xoá', 1)) return;
      }
      dncForm.cac_khoan = (dncForm.cac_khoan || []).filter(function (x) { return x.id !== kid; });
      if (!dncForm.cac_khoan.length) dncForm.cac_khoan = [dncKhoanMoi()];
      dncVe(lichSu);
    };
  });

  b.querySelectorAll('.dncPl').forEach(function (n) {
    n.onclick = function () {
      dncDoc();
      var kid = n.getAttribute('data-kid');
      var k = (dncForm.cac_khoan || []).filter(function (x) { return x.id === kid; })[0];
      if (!k) return;
      var ds = dncForm.loai_nghiep_vu === 'Tạm ứng' ? (dm.phan_loai_tam_ung || []) : (dm.phan_loai || []);
      sheet('Phân loại chi phí', ds.map(function (x) { return { value: x, label: x }; }),
        k.phan_loai || '', function (it) { k.phan_loai = it.value; dncVe(lichSu); }, true);
    };
  });

  b.querySelectorAll('.dncCt').forEach(function (n) {
    n.onclick = function () {
      dncDoc();
      var kid = n.getAttribute('data-kid');
      var k = (dncForm.cac_khoan || []).filter(function (x) { return x.id === kid; })[0];
      if (!k) return;
      sheet('Loại chứng từ đính kèm',
        ((dm.loai_chung_tu) || []).map(function (x) {
          return {
            value: x.ten, label: x.ten,
            phu: (x.la_hoa_don_vat ? 'Có số hoá đơn và mã số thuế' : '') +
                 (x.bat_buoc_tep ? (x.la_hoa_don_vat ? ' · ' : '') + 'Bắt buộc đính tệp' : '')
          };
        }),
        k.loai_chung_tu || '', function (it) { k.loai_chung_tu = it.value; dncVe(lichSu); }, true);
    };
  });

  var nNh = document.getElementById('dncNh');
  if (nNh) nNh.onclick = function () {
    dncDoc();
    nhChon(dncForm.ngan_hang, function (v) { dncForm.ngan_hang = v; dncVe(lichSu); });
  };

  var nYc = document.getElementById('dncYcps');
  if (nYc) nYc.onclick = async function () {
    dncDoc();
    try {
      var yc = (await api('vagabond.de_nghi_chi.ycps_cua_toi', {})).ds || [];
      if (!yc.length) return baoTin('Chưa có YCPS liên quan. Nhờ nhóm Mua hàng R&D lập phiếu và chia sẻ quyền đọc cho bạn, rồi quay lại chọn.');
      sheet('Chọn Yêu cầu mua hàng phát sinh', yc.map(function(x) { return {value: x.name, label: x.name + ' · ' + (x.muc_dich || '')}; }), f.yeu_cau_phat_sinh || '', function(x) { f.yeu_cau_phat_sinh = x.value; dncVe(lichSu); }, true);
    } catch(e) { baoTin(e.message || 'Chưa đọc được yêu cầu mua hàng.'); }
  };
  var nTu = document.getElementById('dncTu');
  if (nTu) nTu.onclick = async function () {
    dncDoc();
    busy(true);
    try { dncTamUng = (await api('vagabond.de_nghi_chi.tam_ung_cua_toi', {})).ds || []; }
    catch (e4) { busy(false); return baoTin((e4 && e4.message) || 'Không đọc được danh sách tạm ứng'); }
    busy(false);
    if (!dncTamUng.length) {
      return baoTin('Anh chị chưa có phiếu tạm ứng nào đã hoàn tất, nên chưa có gì để hoàn ứng. ' +
        'Nếu khoản này không phải hoàn ứng thì đổi Loại nghiệp vụ sang Chi phí.', 'Chưa có tạm ứng');
    }
    sheet('Chọn phiếu tạm ứng',
      dncTamUng.map(function (x) {
        return { value: x.ma, label: x.ma + ' · ' + money(x.da_ung) + ' đ', phu: (x.ten || '') + ' · ' + (x.nhac || '') };
      }),
      dncForm.thuoc_tam_ung || '',
      function (it) { dncForm.yeu_cau_phat_sinh = ''; dncForm.thuoc_tam_ung = it.value; dncVe(lichSu); }, true);
  };

  var nNcc = document.getElementById('dncNcc');
  if (nNcc) nNcc.onclick = async function () {
    dncDoc();
    busy(true);
    var ds = [];
    try { ds = (await api('vagabond.de_nghi_chi.ds_ncc', {})).ncc || []; }
    catch (eN) { busy(false); return baoTin((eN && eN.message) || 'Chưa đọc được danh mục nhà cung cấp.'); }
    busy(false);
    if (!ds.length) return baoTin(dm.nhac_ncc || 'Chưa có nhà cung cấp nào.', 'Chưa có nhà cung cấp');
    var k = await hoiChon('Chọn nhà cung cấp', 'Gõ vài chữ tên để tìm nhanh.', ds.map(function (x) {
      return { k: x.ma, nhan: x.ten, mo_ta: x.nhom || '' };
    }), dncForm.nha_cung_cap || null);
    if (!k) return;
    var x = ds.filter(function (y) { return y.ma === k; })[0] || {};
    dncForm.nha_cung_cap = k;
    dncForm.ten_ncc = x.ten || k;
    /* Tài khoản nhận đổi theo nhà cung cấp: xoá số cũ để máy chủ điền lại. */
    dncForm.ten_tk = ''; dncForm.so_tk = ''; dncForm.ngan_hang = '';
    try {
      var tk = await api('vagabond.de_nghi_chi.goi_y_tai_khoan', { hinh_thuc: dncForm.hinh_thuc, nha_cung_cap: k });
      if (tk) { dncForm.ten_tk = tk.ten_tk || ''; dncForm.so_tk = tk.so_tk || ''; dncForm.ngan_hang = tk.ngan_hang || ''; }
    } catch (eT) { }
    dncVe(lichSu);
  };

  var nLuuMau = document.getElementById('dncLuuMau');
  if (nLuuMau) nLuuMau.onclick = async function () {
    dncDoc();
    if (dncForm.luu_mau) { dncForm.luu_mau = ''; return dncVe(lichSu); }
    var goiY = dncForm.tu_mau || ((dncForm.cac_khoan || [])[0] || {}).noi_dung || '';
    var ten = await hoiChu('Lưu làm mẫu', 'Đặt tên mẫu để tháng sau chọn lại, ví dụ "Nạp Zalo ZBS hàng tháng". Mẫu lưu khi bấm lập phiếu.', goiY);
    if (!ten || !ten.trim()) return;
    dncForm.luu_mau = ten.trim();
    dncVe(lichSu);
  };

  var nLayMau = document.getElementById('dncLayMau');
  if (nLayMau) nLayMau.onclick = async function () {
    dncDoc();
    busy(true);
    var ds = [];
    try { ds = (await api('vagabond.de_nghi_chi.ds_mau', {})).mau || []; }
    catch (eL) { busy(false); return baoTin((eL && eL.message) || 'Chưa đọc được mẫu.'); }
    busy(false);
    if (!ds.length) return baoTin('Anh chị chưa lưu mẫu nào. Lập phiếu, bấm Lưu làm mẫu trước khi gửi, tháng sau chọn lại ở đây.', 'Chưa có mẫu');
    var k = await hoiChon('Lấy từ mẫu', 'Chọn mẫu, máy điền sẵn phiếu. Số tiền sửa lại được.', ds.map(function (x) {
      return { k: x.ma, nhan: x.ten_mau, mo_ta: [x.loai_nghiep_vu, x.ten_ncc, x.so_khoan + ' khoản', money(x.tong_tien) + ' đ'].filter(Boolean).join(' · ') };
    }), null);
    if (!k) return;
    var m = ds.filter(function (y) { return y.ma === k; })[0];
    if (!m) return;
    var du = m.du_lieu || {};
    tdkXoaHet();
    var moi = dncMoi();
    ['loai_nghiep_vu', 'hinh_thuc', 'nha_cung_cap', 'phuong_thuc', 'dien_giai'].forEach(function (o) {
      if (du[o]) moi[o] = du[o];
    });
    moi.ten_ncc = m.ten_ncc || '';
    moi.tu_mau = m.ten_mau;
    moi.cac_khoan = (du.cac_khoan || []).map(function (x) {
      var kh = dncKhoanMoi();
      kh.noi_dung = x.noi_dung || ''; kh.so_tien = x.so_tien ? tienChuoi(x.so_tien) : '';
      kh.phan_loai = x.phan_loai || ''; kh.loai_chung_tu = moi.loai_nghiep_vu === 'Duyệt chi trước' ? '' : (x.loai_chung_tu || '');
      return kh;
    });
    if (!moi.cac_khoan.length) moi.cac_khoan = [dncKhoanMoi()];
    if (moi.nha_cung_cap) {
      try {
        var tk = await api('vagabond.de_nghi_chi.goi_y_tai_khoan', { hinh_thuc: moi.hinh_thuc, nha_cung_cap: moi.nha_cung_cap });
        if (tk) { moi.ten_tk = tk.ten_tk || ''; moi.so_tk = tk.so_tk || ''; moi.ngan_hang = tk.ngan_hang || ''; }
      } catch (eT2) { }
    }
    dncForm = moi;
    dncVe(lichSu);
  };

  var luu = async function (gui) {
    var f2 = dncDoc();
    /* Nhắc CẢ danh sách còn thiếu trong một lần, không bắt sửa một cái rồi
       bấm lại mới biết còn thiếu cái nữa. Máy chủ vẫn kiểm lại lần nữa. */
    var thieu = [];
    (f2.cac_khoan || []).forEach(function (k, i) {
      var stt = 'Khoản ' + (i + 1);
      if (!(k.noi_dung || '').trim()) thieu.push(stt + ': chưa ghi nội dung');
      if (!(soTien(k.so_tien) > 0)) thieu.push(stt + ': chưa nhập số tiền');
      if (!k.phan_loai) thieu.push(stt + ': chưa chọn phân loại');
      if (!k.loai_chung_tu && f2.loai_nghiep_vu !== 'Duyệt chi trước') thieu.push(stt + ': chưa chọn loại chứng từ');
      if (dncCoCT(k.loai_chung_tu).la_hoa_don_vat) {
        if (!(k.so_hoa_don || '').trim()) thieu.push(stt + ': thiếu số hoá đơn');
        if (!k.ngay_hoa_don) thieu.push(stt + ': thiếu ngày hoá đơn');
        if (!(k.mst || '').trim()) thieu.push(stt + ': thiếu mã số thuế người bán');
      }
      if (dncCoCT(k.loai_chung_tu).bat_buoc_tep && !(k.tep || []).length) {
        thieu.push(stt + ': loại chứng từ này bắt buộc đính kèm tệp');
      }
    });
    /* Gửi duyệt thì cả phiếu phải có ít nhất một tấm ảnh. Máy chủ cũng chặn
       câu này, nhưng nó chặn SAU khi phiếu đã lưu, nên bắt ở đây thì anh chị
       không bị đẻ ra một phiếu nháp thừa mỗi lần quên ảnh. */
    if (f2.loai_nghiep_vu === 'Duyệt chi trước' && !f2.nha_cung_cap) thieu.push('Chưa chọn nhà cung cấp nhận tiền');
    if (gui && !thieu.length && f2.loai_nghiep_vu !== 'Duyệt chi trước') {
      var coAnh = (f2.cac_khoan || []).some(function (k) { return (k.tep || []).length; });
      if (!coAnh) {
        return baoTin('Phải đính kèm ít nhất một ảnh bill, hoá đơn hoặc ảnh hàng hoá ' +
          'thì kế toán mới duyệt được. Ô đính kèm nằm ngay trong từng khoản chi.',
          'Chưa có chứng từ');
      }
    }
    if (thieu.length) return baoTin(thieu.join('\n'), 'Còn thiếu');
    busy(true);
    try {
      /* Gửi lên máy chủ thì gửi SỐ, không gửi chuỗi có dấu chấm. Máy chủ
         vẫn cộng lại từ bảng kê (QT-19), nhưng gửi chuỗi lên thì flt() bên
         Python đọc "2.000.000" ra 2.0 - sai một triệu lần mà không báo. */
      var goi = JSON.parse(JSON.stringify(f2));
      (goi.cac_khoan || []).forEach(function (k) { k.so_tien = soTien(k.so_tien); ['may', 'bill', 'da_doc', 'may_dien'].forEach(function (o) { delete k[o]; }); });
      var r = await api('vagabond.de_nghi_chi.tao', { du_lieu: JSON.stringify(goi), gui_luon: gui ? 1 : 0 });
      /* v871: phiếu đã lập rồi mới lưu mẫu. Lưu mẫu hỏng thì phiếu vẫn còn,
         chỉ báo để bấm lại lần sau. */
      if (f2.luu_mau) {
        try { await api('vagabond.de_nghi_chi.luu_mau', { ma_phieu: r.ma, ten_mau: f2.luu_mau }); }
        catch (eM) { toast('Đã lập phiếu nhưng chưa lưu được mẫu: ' + ((eM && eM.message) || ''), 5000); }
      }
      busy(false);
      /* Dọn kho tệp của màn vừa lập. Giữ lại thì phiếu sau mở ra đã thấy sẵn
         ảnh của phiếu trước, mà tệp đó đã buộc vào phiếu trước rồi. */
      tdkXoaHet();
      dncForm = dncMoi();
      toast('Đã lập phiếu ' + r.ma + ' · ' + h(r.nhan_trang_thai), 4000);
      go(scrDeNghiChi, true);
    } catch (e3) { busy(false); baoTin((e3 && e3.message) || 'Không lập được phiếu'); }
  };
  document.getElementById('dncGui').onclick = function () { luu(1); };
  document.getElementById('dncNhap').onclick = function () { luu(0); };
}

/* Tra mã số thuế qua cổng thông tin, điền hộ tên và địa chỉ người bán.

   Ba điều cố ý:
   - KHÔNG ghi đè khi người ta đã tự gõ tên. Máy tra được một cái tên viết
     hoa toàn bộ mà đè lên cái tên người ta vừa gõ đúng là một lần mất công.
   - Tra không ra thì chỉ nhắc, không chặn. Hộ kinh doanh thường không có
     trong cơ sở dữ liệu đăng ký doanh nghiệp, mà hoá đơn của họ vẫn hợp lệ.
   - Chỉ vẽ lại đúng hai ô, không vẽ lại cả trang: người ta vừa rời ô mã số
     thuế và rất có thể đang gõ ô kế tiếp. */
async function dncTraMst(kid, mst) {
  var k = ((dncForm && dncForm.cac_khoan) || []).filter(function (x) { return x.id === kid; })[0];
  if (!k) return;
  k.mst = (mst || '').trim();
  var nhac = document.getElementById('dncMstNhac_' + kid);
  var so = k.mst.replace(/[^0-9]/g, '');
  if (so.length < 10) {
    if (nhac && so.length) nhac.innerHTML = 'Mã số thuế phải 10, 12 hoặc 13 số. Anh chị vui lòng kiểm lại.';
    return;
  }
  if (nhac) nhac.innerHTML = 'Đang tra cổng thông tin...';
  var r = null;
  try { r = await api('vagabond.api.tra_mst', { mst: k.mst }); } catch (e) { r = null; }
  var oTen = document.getElementById('dnk_ten_ban_' + kid);
  var oDc = document.getElementById('dnk_dia_chi_ban_' + kid);
  if (r && r.ok) {
    if (oTen && !(oTen.value || '').trim()) { oTen.value = r.ten || ''; k.ten_ban = r.ten || ''; }
    if (oDc && !(oDc.value || '').trim()) { oDc.value = r.dia_chi || ''; k.dia_chi_ban = r.dia_chi || ''; }
    if (nhac) nhac.innerHTML = 'Đã tra được: <b>' + h(r.ten || '') + '</b>. Sai thì anh chị sửa tay bên dưới.';
    return;
  }
  if (nhac) {
    nhac.innerHTML = (r && r.ly_do === 'khong_tim_thay')
      ? 'Không tìm thấy mã số thuế này trên cổng thông tin. Hộ kinh doanh thường không có ở đó, ' +
        'anh chị gõ tay tên và địa chỉ bên dưới, phiếu vẫn lưu được bình thường.'
      : 'Chưa tra được (mạng hoặc cổng thông tin đang bận). Anh chị vui lòng gõ tay, phiếu vẫn lưu được.';
  }
}


/* ================= Danh sách phiếu thanh toán nội bộ (TTNB) =================

Anh Việt 20/08/2026: *"Bất kỳ phân hệ nào có nút Tạo phiếu thì bắt buộc phải
có màn hình Danh sách để xem lại."*

Chip trạng thái GOM chuỗi duyệt ba cấp lại cho dễ nhìn, chứ không đổi trạng
thái bên dưới: chuỗi mua hàng, giám đốc từ 2 triệu, kế toán là thứ anh Việt
chốt hôm 19/08 và đang chạy đúng. Đổi trạng thái là đổi cả chuỗi đó. */
var ttnbLoc = { chip: 'tat_ca', so_ngay: 30, tim: '' };
/* v940: link tin Zalo đề nghị chi mở thẳng phiếu (/danh-sach-thanh-toan-noi-bo?mo=<mã>). */
var TTNB_MO = null;
try { TTNB_MO = vgbMoTuDiaChi(location.search, location.pathname, '/danh-sach-thanh-toan-noi-bo'); } catch (eTtnbMo) { TTNB_MO = null; }

async function scrTTNB() {
  if (qvChan('DSTTNB')) return;
  /* v940: mở từ tin Zalo thì vào thẳng phiếu, một lần; lùi về là danh sách. */
  if (TTNB_MO) {
    var moTtnb = TTNB_MO; TTNB_MO = null;
    return go(function () { return ttnbCt(moTtnb, true); });
  }
  frame('Thanh toán nội bộ', '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  var kq;
  try { kq = await api('vagabond.de_nghi_chi.ds_man_dsttnb', ttnbLoc); }
  catch (e) {
    frame('Thanh toán nội bộ', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h((e && e.message) || 'Không mở được danh sách') + '</div></div>');
    return;
  }
  ttnbVe(kq);
}

/* v1041: máy soát phiếu đang chờ. Chỉ nói vì sao cần xem, không chặn nút duyệt từng phiếu. */
function ttnbSoatDong(s) {
  if (!s) return '';
  return '<div style="font-size:13px;line-height:1.5;margin-top:6px;color:' + (s.dat ? '#065f46' : '#92400e') + '">' +
    (s.dat ? '✓ Máy soát đạt' : 'Cần xem: ' + h(s.ly_do.join('. '))) + '</div>';
}

async function ttnbDuyetGop(g, xong) {
  var chon = await hoiChonNhieu(g.nhan, 'Bill khớp số tiền, không trùng phiếu khác. Bỏ tích phiếu muốn xem riêng.', g.ds.map(function (x) {
    return { k: x.ma, nhan: (x.ten || x.ma) + ' · ' + money(x.tien) + ' đ', mo_ta: x.ma + (x.nguoi ? ' · ' + x.nguoi : '') };
  }), g.ds.map(function (x) { return x.ma; }), 'Duyệt');
  if (!chon) return;
  busy(true);
  var r;
  try { r = await api('vagabond.ttnb_may_soat.duyet_gop', { buoc: g.buoc, ds_ma: JSON.stringify(chon) }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa duyệt được'); }
  busy(false);
  toast('Đã duyệt ' + r.xong.length + ' phiếu.', 4000);
  xong();
  if (r.bo.length) baoTin(r.bo.map(function (x) { return x.ma + ': ' + x.vi_sao; }).join('\n'), 'Còn ' + r.bo.length + ' phiếu chưa duyệt');
}

function ttnbMau(t) {
  return t === 'Da chi' || t === 'Vao luong' ? '#065f46'
    : (t === 'Hoan tat' || t === 'Cho ke toan' ? '#0a8a4a'
      : (t === 'Bi tra lai' ? '#6b7280'
        : (t === 'Nhap' ? '#98a2b3' : '#b45309')));
}

function ttnbVe(kq) {
  var ds = kq.ds || [], dem = kq.dem || {};
  var html = '';

  html += '<div style="display:flex;gap:7px;margin-bottom:9px">' +
    '<input id="ttnbTim" data-tim-enter="1" value="' + h(ttnbLoc.tim) + '" placeholder="Tìm mã phiếu hoặc nội dung" ' +
    'style="flex:1;border:1.5px solid #e5e7eb;border-radius:9px;padding:9px 12px;font-size:13px">' +
    '<button id="ttnbTimNut" style="flex:none;border:1.5px solid #0f766e;background:#ccfbf1;color:#0f766e;' +
    'border-radius:9px;padding:0 14px;font-size:15px;font-weight:800">🔍</button></div>';

  /* Chip trạng thái. Con số là số THẬT của cả sổ trong khoảng thời gian
     đang chọn, không phải số dòng đang hiện. */
  html += '<div style="padding:2px 0 10px">' + locGon([{ ten: 'Trạng thái', tap: ttnbLoc.chip === 'tat_ca' ? '' : ttnbLoc.chip, html: '<div style="display:flex;gap:7px">' +
    (kq.chip_trang_thai || []).map(function (c) {
      var on = ttnbLoc.chip === c.k;
      return '<button class="posc ttnbC' + (on ? ' posc-on' : '') + '" data-c="' + h(c.k) + '" style="flex:none;border:1.5px solid ' +
        (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' +
        (on ? '#0f766e' : '#374151') + ';border-radius:999px;padding:6px 13px;font-size:12.5px;font-weight:' +
        (on ? '800' : '600') + ';white-space:nowrap">' + h(c.ten) +
        (dem[c.k] !== undefined ? ' · ' + money(dem[c.k]) : '') + '</button>';
    }).join('') + '</div>' },
    { ten: 'Khoảng ngày', ngay: 1, html: '<div style="display:flex;gap:7px">' +
    (kq.chip_thoi_gian || []).map(function (c) {
      var on = String(ttnbLoc.so_ngay) === String(c.k);
      return '<button class="posc ttnbT' + (on ? ' posc-on' : '') + '" data-t="' + h(c.k) + '" style="flex:none;border:1px solid ' +
        (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#f0fdfa' : '#fff') + ';color:' +
        (on ? '#0f766e' : '#6b7280') + ';border-radius:999px;padding:5px 12px;font-size:12px;font-weight:' +
        (on ? '800' : '600') + ';white-space:nowrap">' + h(c.ten) + '</button>';
    }).join('') + '</div>' }]) + '</div>';

  html += '<div class="card" style="padding:12px">Tổng theo bộ lọc: <b>' + money(kq.tong_loc || 0) + ' đ</b></div>' +
    '<button class="btn gh" id="ttnbExcel">Xuất Excel</button>' +
    (kq.duoc_duyet ? '<button class="btn gh" id="ttnbNguoi">Người lập</button>' : '');
  /* v1041: phiếu máy soát đạt thì duyệt một lần cho cả nhóm, vẫn đúng vai từng bước. */
  html += (kq.gop || []).map(function (g, i) {
    return '<button class="btn" data-ttnbgop="' + i + '" style="width:100%;margin:0 0 10px">' + h(g.nhan) + ' ' + g.ds.length +
      ' phiếu · ' + money(g.tien) + ' đ</button>';
  }).join('');
  if (!ds.length) {
    html += '<div class="emp"><div class="e1">🧾</div><div>' +
      (ttnbLoc.tim ? 'Không có phiếu nào khớp "' + h(ttnbLoc.tim) + '".' : 'Chưa có phiếu nào ở nhóm này.') +
      '</div><div style="font-size:12px;color:#9ca3af;margin-top:6px">' +
      'Bấm nút bên dưới để lập phiếu mới.</div></div>';
  } else {
    html += '<div class="card">' + ds.map(function (x) {
      return '<div class="ttnbMo" data-p="' + h(x.name) + '" style="padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="display:flex;align-items:center;gap:9px">' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(x.tieu_de || x.name) + '</b>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' + h(x.name) +
        (x.so_khoan > 1 ? ' · ' + x.so_khoan + ' khoản' : '') +
        ' · ' + h(String(x.creation || '').slice(0, 10)) + ' · ' + h(x.ten_nguoi_tao || 'Chưa có họ tên') + '</div></div>' +
        '<div style="text-align:right"><b style="font-size:15px">' + money(x.tien) + ' đ</b>' +
        '<div style="font-size:11px;font-weight:700;color:' + ttnbMau(x.trang_thai) + '">' +
        h(x.nhan_trang_thai || '') + (x.qua_han ? '<span style="color:#b45309"> · Quá hạn</span>' : '') + '</div></div>' +
        '<div style="flex:none;color:#c9cfda;font-size:17px">›</div></div>' +
        ttnbSoatDong(x.soat) +
        ttnbTienTrinh(x) +
        (x.trang_thai === 'Da chi'
          ? '<div style="font-size:11.5px;color:#065f46;margin-top:5px">Tiền đã ra khỏi tài khoản' +
            (x.ngay_da_chi ? ' lúc ' + h(String(x.ngay_da_chi).slice(0, 16)) : '') +
            (x.ma_gd ? ' · ' + h(x.ma_gd) : '') + '</div>'
          : '') +
        '</div>';
    }).join('') + '</div>';
  }

  var chan = '<div style="display:flex;gap:8px">' +
    (kq.chi_doc ? '' : '<button class="btn" id="ttnbMoi" style="margin:0;flex:2">➕ Lập phiếu mới</button><button class="btn gh" id="ttnbUng">Xin tạm ứng</button>') +
    (kq.duoc_duyet
      ? '<button class="btn gh" id="ttnbSoat" style="margin:0;flex:1">🔄 Đối soát</button>'
      : '') + '</div>';

  var b = frame('Thanh toán nội bộ', html, { footer: chan });

  var chay = function () { go(scrTTNB, true); };
  var oTim = document.getElementById('ttnbTim');
  var nTim = document.getElementById('ttnbTimNut');
  if (nTim) nTim.onclick = function () { ttnbLoc.tim = (oTim && oTim.value || '').trim(); chay(); };
  if (oTim) oTim.onkeydown = function (e) { if (e.key === 'Enter') nTim.onclick(); };

  b.querySelectorAll('[data-ttnbgop]').forEach(function (n) {
    n.onclick = function () { ttnbDuyetGop(kq.gop[Number(n.getAttribute('data-ttnbgop'))], chay); };
  });
  b.querySelectorAll('.ttnbC').forEach(function (n) {
    n.onclick = function () { ttnbLoc.chip = n.getAttribute('data-c'); chay(); };
  });
  b.querySelectorAll('.ttnbT').forEach(function (n) {
    n.onclick = function () { ttnbLoc.so_ngay = Number(n.getAttribute('data-t')); chay(); };
  });
  b.querySelectorAll('.ttnbMo').forEach(function (n) {
    /* v706 rà đường lùi: chi tiết là nấc mới, Back về danh sách. */
    n.onclick = function () { var ma = n.getAttribute('data-p'); go(function () { return ttnbCt(ma, true); }); };
  });

  var nUng = document.getElementById('ttnbUng');
  if (nUng) nUng.onclick = function() { dncForm = dncMoi(); dncForm.loai_nghiep_vu = 'Tạm ứng'; go(scrDeNghiChi); };
  var nNguoi = document.getElementById('ttnbNguoi');
  if (nNguoi) nNguoi.onclick = function() { sheet('Người lập', [{value: '', label: 'Tất cả'}].concat(kq.nguoi_lap || []), ttnbLoc.nguoi_lap || '', function(x) { ttnbLoc.nguoi_lap=x.value; chay(); }, true); };
  var nExcel = document.getElementById('ttnbExcel');
  if (nExcel) nExcel.onclick = async function() { try { var r=await api('vagabond.de_nghi_chi.xuat_excel_dsttnb', ttnbLoc); bcTaiVe(r.ten_file,r.b64,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); } catch(e) { baoTin(e.message || 'Chưa xuất được Excel.'); } };
  var nMoi = document.getElementById('ttnbMoi');
  if (nMoi) nMoi.onclick = function () { dncForm = null; go(scrDeNghiChi); };
  var nSoat = document.getElementById('ttnbSoat');
  if (nSoat) nSoat.onclick = async function () {
    busy(true);
    try {
      var r = await api('vagabond.de_nghi_chi.doi_soat', {});
      busy(false);
      var xx = r.xem_xet || [];
      var trung = xx.filter(function (y) { return y.trung_voi; });
      var chan = xx.filter(function (y) { return !y.trung_voi && y.vi_sao; });
      var lech = xx.filter(function (y) { return !y.trung_voi && !y.vi_sao; });
      baoTin(r.ghi_chu ? r.ghi_chu :
        ('Đã khớp ' + money(r.da_khop || 0) + ' phiếu trên ' + money(r.so_phieu_quet || 0) + ' phiếu chờ chi.' +
         ((r.da_khop || 0) + xx.length <= 5 ? (r.da_khop_rows || []).concat(xx).map(function (x) { return '\n' + (x.phieu || '') + ' · ' + (x.nhan_ngan_hang || 'Chưa xác định tài khoản'); }).join('') : '') +
         (chan.length ? '\n\nCần kiểm tra tài khoản SePay:\n' + chan.map(function (x) { return (x.phieu || x.ho_so || '') + ': ' + x.vi_sao; }).join('\n') : '') +
         (lech.length ? '\n\nCó ' + lech.length + ' phiếu nội dung khớp nhưng SỐ TIỀN LỆCH, cần xem lại.' : '') +
         (trung.length ? '\n\nCó ' + trung.length + ' phiếu trỏ vào giao dịch đã gắn cho phiếu khác.' : '')));
      chay();
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không đối soát được'); }
  };
}

/* Chi tiết một phiếu TTNB, kèm nút duyệt cho đúng người ở đúng bước. */
/* ---------- Khớp SePay cho phiếu thanh toán nội bộ (v294) ----------

Anh Việt 24/08/2026: mọi màn cần đối soát SePay đều phải có đối soát tự động
và nút thủ công ở kế bên.

Kế toán phải duyệt phiếu trước khi khớp tiền. Phiếu Chờ kế toán hiện lời
nhắc; chỉ phiếu Chờ chi mới mở khớp tự động hoặc chọn dòng sao kê thủ công.

Hai nút này gọi thẳng tầng chung `vagabond.doi_soat_sepay`, cùng một cửa với
màn Phiếu hoàn tiền. */
function ttnbKhopSepay(d) {
  if (!d.khop_duoc) {
    if (d.ma_gd) {
      return '<div style="font-size:12px;color:#065f46;background:#f0fdf4;border:1px solid #a7f3d0;' +
        'border-radius:9px;padding:9px 11px;margin-top:9px;line-height:1.6">' +
        'Lệnh chi đã khớp sao kê, giao dịch <b>' + h(d.ma_gd) + '</b>.</div>' +
        (d.bo_sao_ke_duoc ? '<button class="btn gh" id="ttnbBoBo" style="width:100%;margin:8px 0 0">↩️ Bỏ đối chiếu</button>' : '');
    }
    if (d.trang_thai === 'Cho ke toan') return '<div style="padding:9px 0;font-size:13px">Duyệt phiếu trước, sau đó mới khớp sao kê.</div>';
    return '';
  }
  return '<button class="btn gh" id="ttnbKsAuto" style="margin:9px 0 0;width:100%">🔄 Khớp SePay</button>' +
    '<button class="btn gh" id="ttnbKsTay" style="margin:8px 0 0;width:100%">🔎 Khớp SePay thủ công</button>';
}

async function ttnbKhopAuto(d) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.doi_soat_sepay.tu_dong', { loai: 'ttnb', ma_phieu: d.name, so_ngay: 45 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa quét được sao kê.', 'Lỗi'); }
  busy(false);
  if (kq && kq.da_khop) {
    var nhan = (kq.da_khop_rows || []).slice(0, 5).map(function (r) { return r.nhan_ngan_hang || ''; }).filter(Boolean).join(', ');
    toast('Đã khớp lệnh chi, phiếu chuyển sang Đã chi.' + (nhan ? ' ' + nhan : ''), 6500);
    return ttnbCt(d.name, d._cuaDoc);
  }
  var xx = (kq && kq.xem_lai) || [];
  if (xx.length) {
    return baoTin((xx[0].nhan_ngan_hang ? xx[0].nhan_ngan_hang + ': ' : '') + (xx[0].vi_sao || '') + ' Anh chị xem lại rồi dùng nút Khớp SePay thủ công.',
      'Cần người xem');
  }
  baoTin('Chưa thấy dòng tiền ra nào mang mã "' + h(d.name) + '". Nếu tiền đã chuyển rồi ' +
    'thì bấm Khớp SePay thủ công để chọn đúng dòng.', 'Chưa khớp được');
}

async function ttnbFormGdRa(d, taiKhoan) {
  return scrKhopSepay({loai:'ttnb', ma:d.name, lop:'ttnbgd', chon:function (gd,tien) { return ttnbKhopTay(d,gd,tien); }}, {tai_khoan:taiKhoan || ''});
}

async function ttnbKhopTay(d, gd, tien) {
  var lech = Math.abs(Number(tien || 0) - Number(d.tien || 0));
  var cau = 'Gắn ' + (gd.charAt(0) === '[' ? JSON.parse(gd).length + ' dòng sao kê' : 'giao dịch ' + gd) + ' (' + money(tien) + ' đ) vào phiếu ' + d.name + '.' +
    (lech > 1 ? ' Số tiền LỆCH ' + money(lech) + ' đ so với phiếu.' : '') +
    ' Máy sẽ chuyển phiếu sang Đã chi.';
  var ok = await confirmSheet('Khớp lệnh chi thủ công', cau, 'Đúng, khớp phiếu này', lech > 1);
  if (!ok) return;
  busy(true);
  try {
    var kq = await api('vagabond.de_nghi_chi.khop_tay', { phieu: d.name, gd: gd });
    busy(false);
    toast((kq && kq.nhac) || 'Đã khớp.', 5000);
    if (kq && kq.loi) baoTin(kq.loi, 'Bước sau chưa chạy xong');
  } catch (e) {
    busy(false);
    return baoTin((e && e.message) || 'Chưa khớp được.', 'Lỗi');
  }
  ttnbCt(d.name, d._cuaDoc);
}

function ttnbGanNutVe() {
  /* Chi tiết có thể mở từ thông báo, nên nút đầu trang cũng phải về danh
     sách TTNB. Giữ nguyên ttnbLoc để không mất chip, ngày và ô tìm. */
  ['vgbBack', 'ttnbVeDanhSach'].forEach(function (id) {
    var nut = document.getElementById(id);
    if (nut) nut.onclick = function () { go(scrTTNB, S.stack.length > 1); };
  });
}

/* v1040: cùng một ảnh nằm ở nhiều phiếu thì nhắc, không chặn. Khối này đứng trên phần
   tiền nên chỉ in 3 phiếu đầu, còn lại bấm mới mở (mục 17, Codex #1013). */
function ttnbKhoiTrung(ds) {
  ds = ds || [];
  if (!ds.length) return '';
  var dong = ds.map(function (t) {
    return '<div data-ttnbtrung="' + h(t.ma) + '" role="button" tabindex="0" data-phim="1" style="display:flex;gap:10px;align-items:center;' +
      'min-height:48px;padding:8px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(t.ten || t.ma) + '</b>' +
      '<div style="font-size:13px;color:#667085">' + h(t.ma) + '</div></div>' +
      '<div style="text-align:right"><b style="font-size:13.5px">' + money(t.tien) + ' đ</b>' +
      '<div style="font-size:13px;color:#92400e">' + h(t.nhan_trang_thai || '') + '</div></div></div>';
  });
  return '<div class="sec">Phiếu khác dùng cùng ảnh · ' + ds.length + '</div>' +
    '<div class="card" style="padding:12px 14px">' +
    '<div style="font-size:13px;color:#92400e;line-height:1.6">Ảnh chứng từ của phiếu này cũng nằm ở các phiếu dưới đây. ' +
    'Bấm vào từng phiếu để so nội dung, số tiền trước khi duyệt, tránh chi hai lần.</div>' +
    dong.slice(0, 3).join('') +
    (dong.length > 3
      ? '<details><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;font-weight:700;' +
        'color:#0f766e;cursor:pointer;border-top:1px solid #f2f4f7">Xem thêm ' + (dong.length - 3) + ' phiếu</summary>' +
        dong.slice(3).join('') + '</details>'
      : '') + '</div>';
}

async function ttnbCt(ma, cuaDoc) {
  if (cuaDoc && qvChan('DSTTNB')) return;
  frame('Phiếu thanh toán nội bộ', '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  ttnbGanNutVe();
  var d;
  try { d = await api(cuaDoc ? 'vagabond.de_nghi_chi.chi_tiet_dsttnb' : 'vagabond.de_nghi_chi.chi_tiet', { ma_phieu: ma }); }
  catch (e) {
    frame('Phiếu thanh toán nội bộ', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h((e && e.message) || 'Không mở được phiếu') + '</div></div>');
    ttnbGanNutVe();
    return;
  }
  d._cuaDoc = !!cuaDoc;
  var dong = function (n, g, dam) {
    return '<div style="display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #f2f4f7">' +
      '<div style="flex:0 0 40%;font-size:12px;color:#6b7280">' + h(n) + '</div>' +
      '<div style="flex:1;font-size:13.5px;' + (dam ? 'font-weight:800' : 'font-weight:600') +
      ';word-break:break-all">' + h(g === 0 || g ? String(g) : '(chưa có)') + '</div></div>';
  };
  var html = '<div class="card" style="padding:13px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="display:flex;align-items:baseline;gap:10px">' +
    '<div style="flex:1;font-size:13.5px;font-weight:700;color:#0f766e">' + h(d.name) + '</div>' +
    '<div style="font-size:20px;font-weight:800;color:#0f766e">' + money(d.tien) + ' đ</div></div>' +
    '<div style="font-size:12px;color:#0f766e;margin-top:4px">' + h(d.nhan_trang_thai || '') + '</div></div>';

  /* Phieu da huy: noi thang ai huy, luc nao, vi sao. Huy chu khong xoa, nen
     phieu van mo ra doc duoc va phai co cho de doc cai ly do. */
  if (d.trang_thai === 'Da huy') {
    html += '<div class="card" style="padding:12px 14px;background:#f9fafb;border:1px solid #e4e7ec">' +
      '<b style="font-size:13.5px;color:#475467">Phiếu này đã huỷ</b>' +
      '<div style="font-size:12.5px;color:#667085;margin-top:4px">' +
      h(d.ten_nguoi_huy || d.huy_boi || '') + (d.huy_luc ? ' · ' + h(String(d.huy_luc).slice(0, 16)) : '') + '</div>' +
      (d.ly_do_huy ? '<div style="font-size:13px;color:#344054;margin-top:6px">Lý do: ' + h(d.ly_do_huy) + '</div>' : '') +
      '</div>';
  }

  html += '<div class="sec">Bảng kê · ' + ((d.cac_khoan || []).length) + ' khoản</div><div class="card">' +
    (d.cac_khoan || []).map(function (k, i) {
      /* Chứng từ của khoản nào vẽ ngay dưới khoản đó. Dồn hết xuống chân
         phiếu thì kế toán soi một khoản phải tự đoán tấm nào của khoản nào,
         mà đoán sai là duyệt nhầm. */
      var luoi = (k.tep_hien || []).length
        ? '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px">' +
          k.tep_hien.map(function (t) {
            var trong = t.anh
              ? '<img src="' + h(t.url) + '" alt="' + h(t.ten) + '" loading="lazy" ' +
                'style="width:100%;height:100%;object-fit:cover;display:block">'
              : '<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;' +
                'background:#f1f5f9;color:#475569;font-size:12px;font-weight:800">' + h(t.duoi || 'TỆP') + '</div>';
            return '<div style="width:72px">' +
              '<a href="' + h(t.url) + '" target="_blank" rel="noopener" ' +
              'style="display:block;width:72px;height:72px;border-radius:9px;overflow:hidden;' +
              'border:1.5px solid #e5e7eb;background:#fff">' + trong + '</a>' +
              '<div style="font-size:10px;color:#98a2b3;margin-top:3px;line-height:1.3;' +
              'word-break:break-all;max-height:26px;overflow:hidden">' + h(t.ten || '') + '</div></div>';
          }).join('') + '</div>'
        : '';
      return '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
        '<div style="display:flex;gap:10px">' +
        '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(k.noi_dung || '') + '</b>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' + h(k.phan_loai || '') +
        (k.loai_chung_tu ? ' · ' + h(k.loai_chung_tu) : '') +
        (k.so_hoa_don ? ' · HĐ ' + h(k.so_hoa_don) : '') + '</div></div>' +
        '<div style="text-align:right;font-weight:800;font-size:13.5px">' + money(k.so_tien) + ' đ</div></div>' +
        luoi + '</div>';
    }).join('') + '</div>';

  html += ttnbKhoiTrung(d.trung_anh);
  if (d.soat) html += '<div class="sec">Máy soát</div><div class="card" style="padding:6px 14px 12px">' + ttnbSoatDong(d.soat) + '</div>';

  if (d.la_thuong) {
    html += ((d.nhac_thuong || []).length ? '<div class="sec">Nên xem lại</div><div class="card" style="padding:12px 14px;font-size:13px;color:#92400e;line-height:1.6">' +
      d.nhac_thuong.map(h).join('<br>') + '</div>' : '') +
      '<div class="sec">Cộng vào lương</div><div class="card" style="padding:2px 14px 8px">' +
      dong('Ngày sự kiện', dmy(String(d.ngay_su_kien || '').slice(0, 10))) +
      dong('Kỳ lương', d.nhan_thang_luong ? 'Tháng ' + d.nhan_thang_luong : 'Máy xếp khi giám đốc duyệt') + '</div>';
  } else
  html += '<div class="sec">Người nhận tiền</div><div class="card" style="padding:2px 14px 8px">' +
    dong('Hình thức', d.hinh_thuc || '') +
    dong('Phương thức', d.phuong_thuc || '') +
    (d.nha_cung_cap ? dong('Nhà cung cấp', d.ten_ncc || d.nha_cung_cap) : '') +
    dong('Chủ tài khoản', d.ten_tk || '') +
    dong('Số tài khoản', d.so_tk || '', 1) +
    dong('Ngân hàng', d.ngan_hang || '') + '</div>';

  /* v871: Duyệt chi trước chi qua hồ sơ máy soạn; đối soát ở hồ sơ đó. */
  if (d.chi_doc || d.la_thuong) html += '';
  else if (d.la_duyet_truoc) {
    html += '<div class="sec">Hồ sơ chi</div><div class="card" style="padding:12px 14px">' +
      (d.ho_so_tt
        ? dong('Hồ sơ chi', d.ho_so_tt, 1) + dong('Trạng thái', d.nhan_ho_so_tt || '')
        : '<div style="font-size:13px;color:#374151;line-height:1.6">Kế toán duyệt xong, máy soạn hồ sơ chi ở đây.</div>') +
      '</div>';
  } else
  /* Nội dung chuyển khoản: chính chuỗi này là thứ duy nhất phép đối soát bám
     vào, nên phải bày ra thật rõ và chép được. */
  html += '<div class="sec">Đối soát ngân hàng</div><div class="card" style="padding:12px 14px">' +
    dong('Nội dung chuyển khoản', d.noi_dung_ck || '', 1) +
    (d.ma_gd ? dong('Mã giao dịch', d.ma_gd) : '') +
    (d.ngay_da_chi ? dong('Tiền ra lúc', String(d.ngay_da_chi).slice(0, 16)) : '') +
    '<button class="btn gh" id="ttnbChep" style="margin:9px 0 0;width:100%">📋 Chép nội dung chuyển khoản</button>' +
    '<div style="font-size:11.5px;color:#6b7280;margin-top:7px;line-height:1.6">' +
    'Chuyển tiền nên dán ĐÚNG nội dung này thì máy tự đổi phiếu sang ' +
    '<b>Đã chi</b> khi ngân hàng báo có. Gõ khác đi thì bấm hai nút dưới.</div>' +
    ttnbKhopSepay(d) + '</div>';

  if (d.can_tru) {
    var c = d.can_tru;
    html += '<div class="sec">Cấn trừ tạm ứng</div><div class="card" style="padding:12px 14px">' +
      dong('Đã ứng', money(c.da_ung) + ' đ') +
      dong('Đã hoàn ứng', money(c.da_hoan_ung) + ' đ') +
      '<div style="font-size:12.5px;color:#374151;background:#f8fafc;border:1px solid #e5e7eb;' +
      'border-radius:9px;padding:9px 11px;margin-top:8px;line-height:1.6">' + h(c.nhac || '') + '</div></div>';
  }

  /* Nut Huy cua cap giam doc. Truoc 04/09/2026 doctype nay khong co trang
     thai huy nao: phieu lap nham chi co duong "Bi tra lai", ma bi tra lai la
     viec dang cho CHINH nguoi lap sua roi gui lai, khong phai la bo. Nen mot
     phieu nham nam lai trong hop viec cua ho mai mai.

     May chu quyet co ve nut hay khong (`huy_duoc`) va chan lai lan nua trong
     `de_nghi_chi.huy` - an nut chi la lich su. Phieu DA CHI thi may chu tra
     ve huy_duoc = 0, vi tien da roi khoi tai khoan that. */
  if (d.huy_duoc) {
    html += '<div class="card" style="padding:12px 14px">' +
      '<button class="btn gh" id="ttnbHuy" style="width:100%;margin:0;color:#b3261e">🚫 Huỷ phiếu (giám đốc)</button>' +
      '<div style="font-size:11.5px;color:#98a2b3;margin-top:6px;line-height:1.6">' +
      'Huỷ mềm: phiếu vẫn nằm nguyên trong hệ và vẫn tra cứu được, chỉ thôi đi tiếp trong chuỗi duyệt ' +
      'và rời khỏi hộp việc của mọi người. Phiếu đã chi tiền thật thì không huỷ được nữa.</div></div>';
  }

  if (d.hoan_ung_cu && d.trang_thai === 'Cho ke toan' && d.duoc_duyet_buoc_nay) {
    html += '<div class="card"><label>Đã kiểm chứng từ - lý do chấp nhận hoàn ứng thiếu YCPS</label><textarea id="ttnbLyDoCu" class="inp" placeholder="Nhập lý do kế toán chấp nhận ngoại lệ"></textarea></div>';
  }
  var chan = '';
  if (d.duoc_duyet_buoc_nay) {
    chan += '<button class="btn" id="ttnbDuyet" style="margin:0;flex:2">✅ ' +
      (d.trang_thai === 'Cho ke toan' ? 'Duyệt và chi' : 'Duyệt thanh toán nội bộ') + '</button>' +
      '<button class="btn" id="ttnbTra" style="margin:0;flex:1;background:#b3261e;border-color:#b3261e">Trả lại</button>';
  }
  if (d.gui_duoc) chan += '<button class="btn" id="ttnbGui" style="margin:0;flex:2">Gửi duyệt</button>';
  chan += '<button class="btn gh" id="ttnbVeDanhSach" style="margin:0;flex:1">← Quay lại</button>';
  var b = frame('Phiếu thanh toán nội bộ', html, { footer: '<div style="display:flex;gap:8px">' + chan + '</div>' });

  ttnbGanNutVe();

  document.querySelectorAll('[data-ttnbtrung]').forEach(function (n) {
    n.onclick = function () { ttnbCt(n.getAttribute('data-ttnbtrung'), cuaDoc); };
  });
  var nKa = document.getElementById('ttnbKsAuto');
  if (nKa) nKa.onclick = function () { ttnbKhopAuto(d); };
  var nBoBo = document.getElementById('ttnbBoBo');
  if (nBoBo) nBoBo.onclick = function () { return boBoSepay('ttnb', d.name, function () { return ttnbCt(d.name, d._cuaDoc); }); };
  var nKt = document.getElementById('ttnbKsTay');
  if (nKt) nKt.onclick = function () { ttnbFormGdRa(d); };

  var nC = document.getElementById('ttnbChep');
  if (nC) nC.onclick = function () {
    var t = d.noi_dung_ck || '';
    try { navigator.clipboard.writeText(t); toast('Đã chép: ' + t, 4000); }
    catch (e) { baoTin(t, 'Vui lòng chép tay'); }
  };
  var nG = document.getElementById('ttnbGui');
  if (nG) nG.onclick = async function () {
    if (!await hoiCo('Gửi duyệt', 'Gửi phiếu ' + h(d.name) + ' số tiền ' + money(d.tien) + ' đ?', 'Gửi')) return;
    busy(true);
    try {
      await api('vagabond.de_nghi_chi.gui_duyet', { ma_phieu: d.name });
      busy(false);
      ttnbCt(d.name, d._cuaDoc);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Chưa gửi được'); }
  };
  var nD = document.getElementById('ttnbDuyet');
  if (nD) nD.onclick = async function () {
    var oLyDo = document.getElementById('ttnbLyDoCu');
    var lyDoCu = oLyDo ? oLyDo.value.trim() : '';
    if (oLyDo && !lyDoCu) return baoTin('Kế toán cần kiểm chứng từ và nhập lý do chấp nhận ngoại lệ.');
    /* v871: Duyệt chi trước ở bước kế toán thì chọn tài khoản công ty sẽ chi,
       máy soạn hồ sơ chi thẳng từ tài khoản đó, đi thẳng Đã duyệt. */
    var tkChi = '';
    if (d.la_duyet_truoc && d.trang_thai === 'Cho ke toan') {
      busy(true);
      var dstk = [];
      try { dstk = (await api('vagabond.ho_so_tt.ds_tk_cong_ty', {})).tk || []; }
      catch (eK) { busy(false); return baoTin((eK && eK.message) || 'Chưa đọc được tài khoản công ty.'); }
      busy(false);
      if (!dstk.length) return baoTin('Chưa có tài khoản ngân hàng công ty nào gắn tài khoản sổ cái.', 'Chưa có tài khoản chi');
      tkChi = await hoiChon('Chi từ tài khoản nào', 'Máy soạn hồ sơ chi từ tài khoản này, khoản trả trước chờ hoá đơn.', dstk.map(function (t) {
        return { k: t.ma, nhan: t.ten, mo_ta: [t.ngan_hang, t.so_tk ? '···' + String(t.so_tk).slice(-4) : ''].filter(Boolean).join(' · ') };
      }), null);
      if (!tkChi) return;
    }
    if (!await hoiCo('Duyệt thanh toán nội bộ',
      'Duyệt phiếu ' + h(d.name) + ' số tiền ' + money(d.tien) + ' đ?' +
      (tkChi ? '\n\nMáy soạn hồ sơ chi, đi thẳng Đã duyệt, chờ chuyển tiền (không qua giám đốc).' : ''), 'Duyệt')) return;
    busy(true);
    try {
      var r = await api('vagabond.de_nghi_chi.duyet', { ma_phieu: d.name, ghi_chu: lyDoCu, tk_chi: tkChi });
      busy(false);
      toast(r.ho_so_tt ? ('Đã duyệt, máy soạn hồ sơ chi ' + h(r.ho_so_tt)) : ('Đã duyệt, phiếu chuyển sang ' + h(r.nhan_trang_thai || r.trang_thai || '')), 4500);
      ttnbCt(d.name, d._cuaDoc);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không duyệt được'); }
  };
  var nH = document.getElementById('ttnbHuy');
  if (nH) nH.onclick = async function () {
    if (!await hoiCo('Huỷ phiếu ' + d.name,
      'Phiếu chuyển sang Đã huỷ và rời khỏi hộp việc của mọi người.\n\n' +
      'Phiếu KHÔNG bị xoá: vẫn tra cứu được, vẫn mang tên người huỷ và lý do.',
      'Tiếp, ghi lý do', true)) return;
    var ly = await hoiChu('Lý do huỷ phiếu ' + d.name,
      'Ghi rõ vì sao bỏ phiếu này. Đây là dấu vết duy nhất còn lại để sau này hiểu chuyện.',
      '', { nhieu_dong: true, bat_buoc: true, goi_y: 'Ví dụ: lập nhầm, đã có phiếu khác cho cùng khoản này' });
    if (!ly) return;
    busy(true);
    try {
      var rh = await api('vagabond.de_nghi_chi.huy', { ma_phieu: d.name, ly_do: ly });
      busy(false);
      toast('Đã huỷ phiếu ' + d.name, 4000);
      ttnbCt(d.name, d._cuaDoc);
      if (rh && rh.nhac) baoTin(rh.nhac, 'Kỳ lương đã chốt');
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không huỷ được', 'Huỷ phiếu'); }
  };
  var nT = document.getElementById('ttnbTra');
  if (nT) nT.onclick = async function () {
    var ly = await promptSheet('Trả lại phiếu', 'Ghi rõ lý do để người lập biết đường sửa');
    if (!ly) return;
    busy(true);
    try {
      await api('vagabond.de_nghi_chi.tra_lai', { ma_phieu: d.name, ly_do: ly });
      busy(false);
      toast('Đã trả phiếu về cho người lập.', 4000);
      ttnbCt(d.name, d._cuaDoc);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không trả lại được'); }
  };
}


/* v839 (Thu mua báo 16/12/2026): một thư hoá đơn nhà cung cấp trên Việc cần làm. Trước đây chạm
   thẻ mở form Desk Vagabond Hoa Don Thu, vai Thu mua không đọc được và không có lối đóng, nên
   thư nằm mãi. Màn này: tên nhà cung cấp, số hoá đơn, đường dẫn tải, tệp trong thư, và hai nút
   đóng dòng (Đã tải về đính tay, Không cần kèm lý do). */
var HDT_TT = { 'Chỉ có đường dẫn': ['w', 'chờ tải'], 'Lỗi': ['w', 'chờ đính'], 'Chờ khớp': ['w', 'chờ khớp'],
  'Thiếu tệp': ['r', 'thiếu tệp'], 'Đã đính': ['g', 'đã đính'], 'Đã xử lý tay': ['g', 'đã xử lý'], 'Không phải hoá đơn': ['n', 'bỏ qua'] };
async function scrHdThu(ma) {
  var conMan = vgbManNay(scrHdThu);
  frame('Thư hoá đơn', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang mở thư...</div></div>');
  var d;
  try { d = await api('vagabond.hoa_don_thu.xem', { ten: ma }); }
  catch (e) {
    if (!conMan()) return;
    return frame('Thư hoá đơn', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e) || 'Không mở được thư này.') + '</div></div>');
  }
  if (!conMan()) return;
  var t = HDT_TT[d.trang_thai] || ['n', d.trang_thai || ''];
  var html = '<div class="card" style="padding:14px">' +
    '<div style="margin-bottom:6px"><span class="st ' + t[0] + '">' + h(t[1]) + '</span></div>' +
    '<div style="font-size:16px;font-weight:600;line-height:1.35">' + h(d.tieu) + '</div>' +
    '<div style="font-size:13px;color:#4a5061;line-height:1.55;margin-top:4px">' + h(d.tieu_de) + '</div></div>';
  html += '<div class="card">' +
    '<div class="kv"><span>Người gửi</span><b>' + h(d.nguoi_gui || 'Không rõ') + '</b></div>' +
    '<div class="kv"><span>Gửi lúc</span><b>' + h(dmy(String(d.gui_luc || '').slice(0, 10)) + ' ' + String(d.gui_luc || '').slice(11, 16)) + '</b></div>' +
    (d.ghi_chu ? '<div class="kv"><span>Ghi chú</span><b>' + h(d.ghi_chu) + '</b></div>' : '') + '</div>';
  var dd = d.duong_dan || [];
  html += '<div class="sec">Đường dẫn tải hoá đơn</div><div class="card">' + (dd.length ? dd.map(function (u) {
    return '<a href="' + h(u) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;gap:10px;min-height:44px;' +
      'padding:10px 14px;font-size:14px;color:#0B7C93;text-decoration:none;word-break:break-all;border-bottom:1px solid #f0f1f4">🔗 ' + h(u) + '</a>';
  }).join('') : '<div style="padding:12px 14px;font-size:13.5px;color:#6b7280">Thư không có đường dẫn tải.</div>') + '</div>';
  var tep = d.tep || [];
  html += '<div class="sec">Tệp trong thư</div><div class="card">' + (tep.length ? tep.map(function (f) {
    return '<a href="' + h(f.file_url) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;gap:10px;min-height:44px;' +
      'padding:10px 14px;font-size:14px;color:#0B7C93;text-decoration:none;word-break:break-all;border-bottom:1px solid #f0f1f4">📎 ' + h(f.file_name) + '</a>';
  }).join('') : '<div style="padding:12px 14px;font-size:13.5px;color:#6b7280">Thư không kèm tệp. Tải hoá đơn từ đường dẫn ở trên rồi đính vào hồ sơ thanh toán.</div>') + '</div>';
  var chan = d.dong_duoc ? '<div style="display:flex;gap:8px"><button class="btn gh" id="hdtKhong" style="flex:1">Không cần</button>' +
    '<button class="btn" id="hdtXong" style="flex:2">Đã tải về đính tay</button></div>' : '';
  var b = frame('Thư hoá đơn', html, chan ? { footer: chan } : {});
  async function dongThu(cach, lyDo) {
    var conDong = vgbManNay();
    busy(true);
    try {
      var kq = await api('vagabond.hoa_don_thu.dong', { ten: ma, cach: cach, ly_do: lyDo || '' });
      busy(false);
      toast(kq && kq.da_xu_ly ? 'Thư này đã có người xử lý trước.' : 'Đã đóng thư khỏi Việc cần làm.');
      if (!conDong()) return;
      go(function () { return scrHdThu(ma); }, true);
    } catch (e) { busy(false); toast(errMsg(e) || 'Chưa đóng được thư'); }
  }
  var nx = document.getElementById('hdtXong');
  if (nx) nx.onclick = async function () {
    if (!(await confirmSheet('Đã tải về đính tay', 'Bạn đã tải hoá đơn của thư này và đính vào hồ sơ thanh toán. Thư sẽ rời Việc cần làm.', 'Đóng thư'))) return;
    dongThu('da_dinh');
  };
  var nk = document.getElementById('hdtKhong');
  if (nk) nk.onclick = async function () {
    var ly = await hoiChu('Không cần tải hoá đơn này', 'Ghi ngắn vì sao, để kế toán đọc lại được.', '', { bat_buoc: true, goi_y: 'Ví dụ: hồ sơ đã thanh toán bằng bản M-Invoice' });
    if (!ly) return;
    dongThu('khong_can', ly);
  };
  return b;
}
