/* ---------------- Bánh sỉ trên web: Đơn sỉ web, Khách sỉ web (v630)

   Anh Việt chốt 02/11/2026 (Phần 2 đề xuất, hướng sau góp ý Codex vòng 1):
   quán cà phê, khách sạn, nhà hàng đăng ký trên trang /banh-si, Sales gọi lại
   rồi duyệt ở đây; giá RIÊNG từng khách; khách đặt trên web thành phiếu đặt
   trong app; ngày giao là bước riêng (phiếu giao hàng + hoá đơn).

   Hai màn:
     - Đơn sỉ web (BSI): đơn theo ngày giao. Sales, cửa hàng, kho, kế toán
       giao hàng và xuất hoá đơn; bếp chỉ xem món và số lượng (máy chủ bỏ mọi
       số tiền khỏi gói trả về cho vai bếp).
     - Khách sỉ web (BSIKH): đăng ký chờ duyệt, khách đang đặt, giá riêng từng
       khách (gợi ý giá đã trả gần nhất từ hoá đơn và mã sỉ BAWS).

   Mọi con số (tổng, VAT, còn phải thu, trạng thái) do máy chủ tính
   (banh_si.tom_tat), màn chỉ hiện. Quyền chặn thật ở máy chủ; hai danh sách
   dưới chỉ để ẩn thẻ và phải trùng tuyệt đối máy chủ (ca thu_banh_si_630). */
var QUYEN_BSI_SALES = ['Sales User', 'Sales Manager', 'System Manager', 'Giám đốc'];
var QUYEN_BSI_XEM = ['Sales User', 'Sales Manager', 'System Manager', 'VGB - Quản lý cửa hàng',
  'Accounts User', 'Accounts Manager', 'Giám đốc', 'Stock User', 'Stock Manager',
  'Manufacturing User', 'Manufacturing Manager'];
function coQuyenBsiSales() { return QUYEN_BSI_SALES.some(function (v) { return hasRole(v); }); }
function coQuyenBsiXem() { return QUYEN_BSI_XEM.some(function (v) { return hasRole(v); }); }

var bsiTt = '';
var bsiTim = '';
/* Codex #531 vòng 3 (AGENTS 2b.3): hàng nhóm là khách, hàng ngày theo ngày
   giao. Mặc định "Mọi" để không giấu đơn nào khi mới mở màn. */
var bsiKhach = '';
var bsiNgay = '';
var bsiMo = '';
var BSI_MAU = {
  cho_tt: { ic: '⏳', nen: '#fef3c7', chu: '#92400e', mau: '#b45309' },
  cho_giao: { ic: '📦', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' },
  da_giao: { ic: '✅', nen: '#dcfce7', chu: '#166534', mau: '#15803d' },
  da_huy: { ic: '✕', nen: '#e5e7eb', chu: '#475467', mau: '#98a2b3' },
};
var BSI_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];

function bsiDdMm(s) {
  var p = String(s || '').slice(0, 10).split('-');
  return p.length === 3 ? p[2] + '/' + p[1] : String(s || '');
}
function bsiNhanNgay(ngay, homNay) {
  var p = String(ngay || '').split('-'), q = String(homNay || '').split('-');
  var d = new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1), n = new Date(+q[0], (+q[1] || 1) - 1, +q[2] || 1);
  var lech = Math.round((d - n) / 86400000);
  var dau = lech === 0 ? 'Hôm nay · ' : lech === 1 ? 'Ngày mai · ' : lech < 0 ? 'Đã qua · ' : '';
  return (dau + BSI_THU[d.getDay()] + ' ' + bsiDdMm(ngay)).toUpperCase();
}
function bsiChip(r) {
  var m = BSI_MAU[r.trang_thai] || BSI_MAU.cho_giao;
  return '<span style="background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700;white-space:nowrap">' +
    m.ic + ' ' + h(r.nhan) + '</span>';
}
/* AGENTS 2b.4: khách có logo (Customer.image, máy chủ chỉ trả ảnh /files/
   công khai) thì hiện logo qua anhMon; chưa có thì ô biểu tượng nhóm 🏢. */
/* v770 (#704 đợt 2): lịch giao tách khỏi trạng thái tiền. Chip lịch chỉ hiện khi
   chưa chốt (vàng chờ xếp, xanh dương chờ khách), màu luôn kèm chữ. */
var BSI_LICH = {
  cho_xep: { ic: '🗓', nen: '#fef3c7', chu: '#92400e' },
  cho_khach: { ic: '⏳', nen: '#e0f2fe', chu: '#075985' },
};
function bsiChipLich(r) {
  var m = BSI_LICH[r.lich];
  if (!m) return '';
  return '<span data-bsilich="' + h(r.lich) + '" style="background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700;white-space:nowrap">' +
    m.ic + ' ' + h(r.lich_nhan) + '</span>';
}
function bsiNgayHen(r) { return r.ngay_hen || r.ngay; }
function bsiLogo(url) {
  return url ? anhMon(url) : '<div class="imm immp">🏢</div>';
}
function bsiKhop(r, q) {
  return vgbKhop([r.ma, r.khach, r.ma_khach].concat((r.dong || []).map(function (d) { return d.ten; })), q);
}
function bsiThe(r, coTien) {
  var nhap = (r.phieu || []).filter(function (p) { return p.docstatus === 0; }).length;
  return '<div class="card" data-bsithe="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="padding:12px 13px;cursor:pointer;min-height:44px">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px">' +
    '<span style="font-size:15.5px;font-weight:800;color:#0b2a33">' + h(r.ma) + '</span>' +
    '<span style="display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end">' + bsiChipLich(r) + bsiChip(r) + '</span></div>' +
    '<div style="display:flex;align-items:center;gap:10px;margin-top:4px">' + bsiLogo(r.logo) +
    '<div style="font-weight:700;font-size:15px;flex:1;min-width:0">' + h(r.khach) + '</div></div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px">' + (r.dong || []).length + ' món · ' + money(r.so_cai) + ' cái' +
    (coTien ? ' · ' + (r.tra_truoc ? 'Trả trước' : 'Trả cuối kỳ') : '') + '</div>' +
    (coTien ? '<div style="display:flex;justify-content:space-between;font-size:13.5px;margin-top:6px"><span>Tổng ' + money(r.tong) + 'đ</span>' +
      (r.trang_thai === 'cho_tt' ? '<b style="color:#b45309">Chờ ' + money(r.con_lai) + 'đ</b>' : '') + '</div>' : '') +
    (nhap ? '<div style="font-size:12.5px;color:#0369a1;margin-top:4px">' + nhap + ' phiếu chuyển khoản chờ kế toán ghi sổ</div>' : '') +
    '</div>';
}
function bsiTomTat(kq) {
  var rows = kq.rows || [], dem = kq.dem || {};
  var mo = rows.filter(function (r) { return r.trang_thai === 'cho_tt' || r.trang_thai === 'cho_giao'; });
  var cai = mo.reduce(function (a, r) { return a + (r.so_cai || 0); }, 0);
  var o = (kq.trang_thai || []).filter(function (t) { return t.k !== 'da_huy'; }).map(function (t) {
    var m = BSI_MAU[t.k] || BSI_MAU.cho_giao, chon = bsiTt === t.k;
    return '<button class="btn gh" data-bsiso="' + h(t.k) + '" style="margin:0;min-height:44px;padding:8px 10px;text-align:left;display:block;width:100%;border-radius:11px;' +
      (chon ? 'border:2px solid ' + m.mau + ';' : '') + '"><div style="font-size:12.5px;color:#475467">' + m.ic + ' ' + h(t.ten) + '</div>' +
      '<div style="font-size:17px;font-weight:800;color:' + ((dem[t.k] || 0) ? m.mau : '#98a2b3') + '">' + (dem[t.k] || 0) + ' đơn</div></button>';
  }).join('');
  return '<div class="card" data-bsitom="1" style="padding:12px 13px">' +
    '<div style="font-size:11.5px;color:#98a2b3;letter-spacing:.4px">ĐƠN SỈ WEB CHƯA GIAO</div>' +
    '<div style="font-size:21px;font-weight:800;margin:2px 0 8px">' + mo.length + ' đơn · ' + money(cai) + ' cái</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px">' + o + '</div></div>';
}
function bsiVeDs(kq) {
  var tatCa = kq.rows || [];
  var ds = tatCa.filter(function (r) { return bsiTim ? bsiKhop(r, bsiTim) : locKhop(bsiTt, r.trang_thai); });
  var html = '';
  if (bsiTim || bsiTt || bsiKhach || bsiNgay) {
    html += '<div data-bsiloc="1" style="display:flex;justify-content:space-between;gap:8px;margin:0 14px 4px;padding:8px 10px;border-radius:8px;background:#fffaeb;font-size:13px">' +
      '<span>Đang lọc' + (bsiTim ? ' "' + h(bsiTim) + '"' : '') + '</span><b>' + ds.length + ' đơn · ' +
      money(ds.reduce(function (a, r) { return a + (r.so_cai || 0); }, 0)) + ' cái</b></div>';
  }
  if (!ds.length) {
    return html + '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🏢</div><div>' +
      (tatCa.length || kq.tong_goc ? 'Không có đơn nào khớp bộ lọc. Bấm Tất cả, Mọi khách hoặc Mọi ngày để xem hết.' :
        'Chưa có đơn sỉ trên web. Khách sỉ đã duyệt đặt ở trang Bánh sỉ, đơn hiện ở đây theo ngày giao.') + '</div></div></div>';
  }
  var ngayCu = '';
  ds.forEach(function (r) {
    if (bsiNgayHen(r) !== ngayCu) {
      ngayCu = bsiNgayHen(r);
      html += '<div style="font-size:13px;font-weight:700;color:#475467;margin:14px 16px 2px;letter-spacing:.3px">' + h(bsiNhanNgay(ngayCu, kq.hom_nay)) + '</div>';
    }
    html += bsiThe(r, !!kq.co_tien);
  });
  return html;
}

async function scrDonSiWeb() {
  var tieuDe = 'Đơn sỉ web';
  if (!coQuyenBsiXem()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Sales, cửa hàng, kho, bếp, kế toán và giám đốc.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn sỉ...</div></div>');
  var conMan = vgbManNay(scrDonSiWeb);
  var kq;
  try { kq = await api('vagabond.banh_si.ds_don', {}); }
  catch (e) { if (!conMan()) return; frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Kiểm tra mạng rồi mở lại màn.</div></div>'); return; }
  if (!conMan()) return;
  /* Lọc khách và ngày giao áp cả thẻ tóm tắt lẫn danh sách; mỗi hàng chip đếm
     theo các hàng còn lại để số trên chip khớp số thẻ hiện ra. */
  var goc = kq.rows || [], homNay = kq.hom_nay;
  var theoNgay = goc.filter(function (r) { return dsTrongKhoangToi(bsiNgayHen(r), bsiNgay, homNay); });
  var theoKhach = goc.filter(function (r) { return locKhop(bsiKhach, r.khach); });
  var loc = theoNgay.filter(function (r) { return locKhop(bsiKhach, r.khach); });
  var kqLoc = Object.assign({}, kq, { rows: loc, dem: dsDemTheo(loc, function (r) { return r.trang_thai; }), tong_goc: goc.length });
  var cacKhach = [];
  goc.forEach(function (r) { if (r.khach && cacKhach.indexOf(r.khach) < 0) cacKhach.push(r.khach); });
  var cc = {
    ma: 'bsi',
    ho: [{ k: 'tt', nhieu: 1, chon: bsiTt, mau: '#0d9488', tatCa: 'Tất cả', dem: kqLoc.dem,
      ds: (kq.trang_thai || []).map(function (t) { return { k: t.k, ten: t.ten, ic: (BSI_MAU[t.k] || {}).ic }; }) },
      { k: 'khach', nhieu: 1, chon: bsiKhach, tatCa: 'Mọi khách', dem: dsDemTheo(theoNgay, function (r) { return r.khach; }),
        ds: cacKhach.sort().map(function (d) { return { k: d, ten: dsNhanGon(d), ic: '🏢' }; }) },
      { k: 'ngay', chon: bsiNgay, mau: '#b45309', tatCa: 'Mọi ngày', dem: dsDemKhoangToi(theoKhach, homNay), ds: dsKhoangToi() }],
    tim: { gt: bsiTim, goiY: '🔎 Tìm mã đơn, tên khách, tên món' },
  };
  var html = dsCongCu(cc) + bsiTomTat(kqLoc) + '<div id="bsiDs">' + bsiVeDs(kqLoc) + '</div>' +
    '<div style="font-size:12px;color:#98a2b3;margin:10px 16px 18px;line-height:1.5">Ngày giao sớm nhất là ngày đặt + 3. Khách trả cuối kỳ: giao được ngay, hoá đơn ghi công nợ hạn 15 ngày. Khách trả trước: tiền về và kế toán ghi sổ phiếu thu rồi mới giao.</div>';
  if (!conMan()) return;
  var than = frame(tieuDe, html);
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'tt') { bsiTt = k || ''; bsiTim = ''; }
    else if (ho === 'khach') bsiKhach = k || '';
    else if (ho === 'ngay') bsiNgay = k || '';
    else if (ho === 'tim') bsiTim = k;
    go(scrDonSiWeb, true);
  });
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-bsiso]');
    if (t) { var k = t.getAttribute('data-bsiso'); bsiTt = bsiTt === k ? '' : k; bsiTim = ''; go(scrDonSiWeb, true); return; }
    t = e.target.closest('[data-bsithe]');
    if (t) { bsiMo = t.getAttribute('data-bsithe'); go(scrDonSiWebCt); }
  });
  var o = document.getElementById('bsiDsTim');
  if (o) o.addEventListener('input', function () { bsiTim = o.value.trim(); var d = document.getElementById('bsiDs'); if (d) d.innerHTML = bsiVeDs(kqLoc); });
}

function bsiMoSheet(html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  /* v1101 (Codex PR 1084): .shb chung ẩn phần tràn; sheet dài (nhiều người đặt, Thêm quán) phải cuộn được tới nút Lưu. */
  ov.innerHTML = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 18px);overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain">' +
    '<div style="width:40px;height:4px;background:#d0d5dd;border-radius:2px;margin:0 auto 8px"></div>' + html + '</div>';
  document.body.appendChild(ov);
  ov.addEventListener('click', function (e) { if (e.target === ov) ov.remove(); });
  return ov;
}
/* Xong một việc thì vẽ lại chỗ đang đứng: `man` là một màn, hoặc chính đơn sỉ đang mở (r.lai do nơi mở đơn gắn). */
function bsiVeLai(man) {
  return typeof man === 'function' ? go(man, true) : man.lai();
}
async function bsiGoi(method, args, xong, man) {
  busy(true);
  try {
    var kq = await api(method, args);
    busy(false);
    if (kq && kq.nhac) toast(kq.nhac, 8000);
    else if (xong) toast(xong, 3600);
    if (man) bsiVeLai(man);
    return kq || true;
  } catch (e) {
    busy(false);
    toast(errMsg(e), 6000);
    return false;
  }
}
function bsiDocAnh(tep) {
  return new Promise(function (xong) {
    if (!tep) { xong(null); return; }
    var fr = new FileReader();
    fr.onload = function () { xong({ ten: tep.name, noi_dung: String(fr.result || '') }); };
    fr.onerror = function () { xong(null); };
    fr.readAsDataURL(tep);
  });
}
/* v1287 THUẦN: "Baker 3 món, Pastry 1 món" của đơn khi để mỗi món theo kho của nó. */
function bsiKhoMon(ds) { return (ds || []).map(function (k) { return k.ten + ' ' + money(k.so) + ' món'; }).join(', '); }
/* v1287 THUẦN: dòng "Hoá đơn đứng tên" dùng ở sheet Giao hàng và màn Giá khách sỉ. */
function bsiDungTen(x) {
  if (!x) return '';
  return x.le ? '<span style="color:#b45309">Chưa khai, hoá đơn sẽ ghi Bán cho người tiêu dùng</span>' : h(x.ten_cty) + (x.mst ? ' · MST ' + h(x.mst) : '');
}
/* Màn con của scrGiaSi: chọn công ty đứng tên hoá đơn sỉ của quán, thêm sửa bằng đúng sheet công ty của Madeleine. */
function bsiSheetXhd(k, xong) {
  var ds = k.cong_ty || [], x = k.xhd || {};
  function mo(c) { htkFormCongTy(k.name, Object.assign({}, c, { mac_dinh: 1 }), xong); }
  if (!ds.length) return mo(x.le ? {} : Object.assign({ moi: 1 }, x));
  sheet('Hoá đơn đứng tên', ds.map(function (c, i) { return { label: c.ten_cty || 'Chưa có tên công ty', phu: c.mst ? 'MST ' + c.mst : 'Không có mã số thuế', value: String(i), icon: '🧾' }; })
    .concat([{ label: 'Thêm công ty', phu: 'Gõ mã số thuế rồi bấm Tra để máy điền', value: 'them', icon: '＋' }]), null, function (it) { mo(it.value === 'them' ? {} : ds[+it.value]); }, ds.length > 7 ? 'tim' : '');
}

function bsiSheetGiao(r) {
  /* v1287: mặc định mỗi món trừ ở kho của nó; chỉ món chưa khai kho mới phải chọn. Chọn một kho là cho riêng lần này. */
  var dsKho = r.kho || [], theoMon = (r.kho_mon || []).length > 0, kho = '';
  var TEN_MON = 'Kho của từng món', giaiKho = bsiKhoMon(r.kho_mon);
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Giao hàng và xuất hoá đơn</div>' +
    '<div style="font-size:14px;color:#475467;line-height:1.6">' + h(r.ma) + ' · ' + h(r.khach) + '<br>' + (r.dong || []).length + ' món · ' + money(r.so_cai) + ' cái · tổng ' + money(r.tong) + 'đ</div>' +
    (r.phi_tt === 'chua_ro' ? '<div data-bsinhacphi="1" style="font-size:14px;color:#b42318;font-weight:700;line-height:1.5;margin-top:6px">Đơn chưa có phí giao. Xuất hoá đơn rồi thì không cộng phí vào đơn này được nữa.</div>' +
      (r.xep_duoc ? '<button type="button" class="btn gh" data-bsiphi="1" style="margin:8px 0 0;width:100%;min-height:44px">Điền phí giao</button>' : '') : '') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Kho xuất hàng</div>' +
    '<button class="card" data-bsichonkho="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;margin:0;padding:10px 12px;min-height:48px;text-align:left;cursor:pointer">' +
    '<span style="font-size:20px">🏬</span><span style="flex:1"><b id="bsiKhoTen">' + (theoMon ? TEN_MON : 'Chọn kho') + '</b>' +
    '<div id="bsiKhoGiai" style="font-size:13px;color:#475467">' + h(giaiKho) + '</div></span><span>›</span></button>' +
    '<div style="font-size:13px;color:#475467;margin-top:6px">Kho chưa đủ hàng vẫn xuất được, phần thiếu máy tự trừ khi hàng về.</div>' +
    (r.xhd ? '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 4px">Hoá đơn đứng tên</div><div data-bsixhdten="1" style="font-size:14px;line-height:1.5">' + bsiDungTen(r.xhd) + '</div>' +
      (r.xhd.le && coQuyenBsiSales() ? '<button type="button" class="btn gh" data-bsixhd="1" style="margin:8px 0 0;width:100%;min-height:44px">Khai tên xuất hoá đơn</button>' : '') : '') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Người nhận bên khách (không bắt buộc)</div>' +
    '<input class="nt" id="bsiNguoiNhan" maxlength="140" placeholder="Ví dụ: chị Lan, quản lý quầy" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box">' +
    '<div style="font-size:12.5px;color:#475467;margin:10px 0 12px;line-height:1.5">' +
    (r.tra_truoc ? 'Hoá đơn ngày hôm nay, phương thức Trả trước, cấn đúng các phiếu thu đã ghi sổ của đơn.' :
      'Hoá đơn ngày hôm nay, phương thức Công nợ, hạn trả 15 ngày; khách thấy trên trang Bánh sỉ và màn Công nợ.') + '</div>' +
    '<button class="btn" data-bsigiaook="1" style="margin:0">Giao hàng và xuất hoá đơn</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    if (e.target.closest('[data-bsiphi]')) { ov.remove(); bsiSheetPhi(r); return; }
    if (e.target.closest('[data-bsichonkho]')) {
      sheet('Chọn kho xuất', (theoMon ? [{ label: TEN_MON, phu: giaiKho, value: '', icon: '🧁' }] : []).concat(dsKho.map(function (k) { return { label: k.ten, value: k.ma, icon: '🏬' }; })), kho, function (it) {
        kho = it.value; ov.querySelector('#bsiKhoTen').textContent = it.label;
        ov.querySelector('#bsiKhoGiai').textContent = kho ? 'Mọi món của đơn lấy ở kho này' : giaiKho;
      }, dsKho.length > 7 ? 'tim' : '');
      return;
    }
    if (e.target.closest('[data-bsixhd]')) { ov.remove(); htkFormCongTy(r.ma_khach, { mac_dinh: 1 }, function () { bsiVeLai(r); }); return; }
    var t = e.target.closest('[data-bsigiaook]');
    if (t) {
      if (!kho && !theoMon) { toast('Chọn kho xuất hàng.', 3000); return; }
      t.disabled = true;
      var ok = await bsiGoi('vagabond.banh_si.giao_hang', { name: r.name, kho: kho, nguoi_nhan: ov.querySelector('#bsiNguoiNhan').value.trim() },
        'Đã giao ' + r.ma + ' và xuất hoá đơn', r);
      if (ok) ov.remove(); else t.disabled = false;
    }
  });
}

function bsiSheetHuy(r) {
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Huỷ đơn ' + h(r.ma) + '</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5">Chỉ huỷ được đơn chưa giao và chưa có tiền chuyển về. Đơn đã có tiền phải lập phiếu hoàn tiền.</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Lý do (bắt buộc)</div>' +
    '<textarea class="nt" id="bsiLyDo" rows="2" maxlength="300" placeholder="Ví dụ: khách báo đổi ngày, đặt lại đơn khác"></textarea>' +
    '<button class="btn" data-bsihuyok="1" style="margin:12px 0 0;background:#fff;border:2px solid #d92d20;color:#d92d20">Huỷ đơn</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Không huỷ</button>');
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-bsihuyok]');
    if (!t) return;
    var lyDo = ov.querySelector('#bsiLyDo').value.replace(/\s+/g, ' ').trim();
    if (lyDo.length < 5) { toast('Ghi lý do huỷ.', 3000); return; }
    t.disabled = true;
    var ok = await bsiGoi('vagabond.banh_si.huy_don', { name: r.name, ly_do: lyDo }, 'Đã huỷ đơn ' + r.ma, r);
    if (ok) ov.remove(); else t.disabled = false;
  });
}

function bsiSheetQr(r) {
  var q = r.qr || {};
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Chờ khách chuyển khoản</div>' +
    '<div style="font-size:14px;color:#475467">' + h(r.ma) + ' · còn ' + money(r.con_lai) + 'đ</div>' +
    (q.anh ? '<div style="text-align:center;margin-top:8px"><img alt="Mã QR chuyển khoản" src="' + h(q.anh) + '" style="width:220px;height:220px;background:#fff"></div>' :
      '<div style="color:#b3261e;font-size:13.5px;margin-top:8px">Không vẽ được mã QR. Đọc số tài khoản bên dưới cho khách chuyển tay.</div>') +
    '<div style="font-size:13.5px;line-height:1.7;margin:8px 0">' + h(q.ngan_hang || '') + ' · ' + h(q.stk || '') + '<br>Nội dung: <b>' + h(q.noi_dung || r.ma) + '</b></div>' +
    '<button class="btn" data-bsikiem="1" style="margin:0">Khách đã chuyển, kiểm tiền về</button>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:8px;line-height:1.5">Tiền về thì máy lập phiếu thu chờ kế toán đính giấy báo Có và ghi sổ. Ghi sổ xong mới giao được.</div>');
  ov.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-bsikiem]');
    if (!t) return;
    t.disabled = true;
    busy(true);
    try {
      var kq = await api('vagabond.banh_si.kiem_tien_ve', { name: r.name });
      busy(false);
      if (kq && kq.lap) { toast('Đã thấy tiền về, máy lập phiếu thu chờ kế toán ghi sổ.', 4200); ov.remove(); bsiVeLai(r); }
      else { toast('Chưa thấy tiền về. Chờ một hai phút rồi bấm lại.', 4200); t.disabled = false; }
    } catch (er) { busy(false); toast(errMsg(er), 6000); t.disabled = false; }
  });
}

/* Khối NHẬN BÁNH của đơn sỉ: ngày giao, nơi giao, người đặt, cùng khuôn với đơn lẻ ở màn Đơn hàng (anh Việt 30/12/2026).
   Hai mốc ngày của v770 chỉ hiện khi khác nhau; ngày Bếp làm (v786) ở một dòng riêng.
   Nơi giao dùng chung Sổ địa chỉ khách, đơn sau tự điền (27/12/2026). */
function bsiKhoiNhan(r) {
  var g = r.giao || {}, v = r.van_don || {}, nd = r.nguoi_dat || {}, mo = r.trang_thai === 'cho_tt' || r.trang_thai === 'cho_giao';
  var ngay = function (n) { return h(sddNgayThuong(n, today())); };
  var nut = 'type="button" style="min-height:44px;margin:0;padding:0 10px;border-radius:999px;border:1.5px solid #cfd6de;background:#fff;color:#0b2a33;font:inherit;font-size:14.5px;font-weight:700;cursor:pointer"';
  var nhac = r.lich === 'cho_xep' ? 'Xem lịch Bếp ở màn Kiểm bánh rồi chốt ngày. Chưa chốt thì Bếp chưa tính đơn này.' :
    r.lich === 'cho_khach' ? 'Khách bấm đồng ý ngày mới trên trang Bánh sỉ thì đơn mới tính là đã chốt.' : '';
  var ds = (r.xep_duoc && r.ngay_muon ? '<button data-bsidoilich="1" ' + nut + '>' + (r.lich === 'cho_xep' ? 'Chốt ngày giao' : 'Dời ngày giao') + '</button>' : '') +
    (r.giao && isSales() && r.trang_thai !== 'da_huy' && v.trang_thai !== 'Đã giao' ? '<button data-bsidiachi="1" ' + nut + '>' + (g.dia_chi ? 'Đổi địa chỉ' : 'Thêm địa chỉ') + '</button>' : '');
  return sddKhoi('NHẬN BÁNH', '<div data-bsithelich="1"><div data-bsithegiao="1">' +
    sddDongXem('Ngày giao', '<b>' + ngay(bsiNgayHen(r)) + '</b> ' + bsiChipLich(r)) +
    sddDongXem('Khách muốn', r.ngay_muon && r.ngay_muon !== bsiNgayHen(r) ? ngay(r.ngay_muon) : '') +
    sddDongXem('Bếp làm', mo && r.ngay_lam ? h(BSI_THU[new Date(r.ngay_lam + 'T00:00:00').getDay()] + ' ' + bsiDdMm(r.ngay_lam)) + (r.lam_da_xep ? '' : ' (dự kiến)') : '') +
    sddDongXem('Địa chỉ', !r.giao ? '' : g.dia_chi ? h(g.dia_chi) : '<b style="color:#b42318">Quán chưa có địa chỉ giao</b>') +
    sddDongXem('Người nhận', h([g.nguoi_nhan, g.sdt_nhan].filter(Boolean).join(' · '))) +
    sddDongXem('Người đặt', nd.sdt ? h([(nd.ten || 'Chưa ghi tên') + (nd.chuc_vu ? ' (' + nd.chuc_vu + ')' : ''), nd.sdt].join(' · ')) : '') +
    sddDongXem('Ghi chú', h([r.ghi_chu, g.ghi_chu].filter(Boolean).join(' · '))) +
    (nhac ? '<div style="font-size:13.5px;color:#475467;line-height:1.5;margin-top:4px">' + nhac + '</div>' : '') +
    (ds ? '<div class="sdd-nut">' + ds + '</div>' : '') + '</div></div>');
}
/* Khối GIAO HÀNG khi mở từ màn Đơn sỉ web. Ở màn Đơn hàng thì dùng khối của đơn lẻ (sddKhoiGiao). */
function bsiKhoiGiao(r) {
  var v = r.van_don || {}, con = v.name && v.trang_thai !== 'Đã giao' && v.trang_thai !== 'Huỷ';
  if (!v.name) return '';
  return sddKhoi('GIAO HÀNG', sddDongXem('Người giao', v.nguoi_giao ? '<b>' + h(v.nguoi_giao) + '</b>' : con ? '<b style="color:#c2410c">Chưa có</b>' : '') +
    sddDongXem('Tình trạng', h(v.nhan || v.trang_thai)) +
    (con && isSales() ? '<button type="button" class="btn gh" data-bsiphancong="1" style="margin:8px 0 0;width:100%;min-height:44px">' + (v.nguoi_giao ? 'Đổi người giao' : 'Phân công giao hàng') + '</button>' : ''));
}
function bsiKhoiMon(r) {
  var coTien = r.tong != null;
  return sddKhoi('MÓN · ' + (r.dong || []).length + ' MÓN, ' + money(r.so_cai) + ' CÁI', (r.dong || []).map(function (d) {
    return '<div data-bsidong="' + h(d.ma) + '">' + sddMonDong(d.ten, d.anh, '<span style="flex:none;text-align:right"><b style="font-size:15px">' + vdSl(d.sl) + '</b>' +
      (coTien ? '<span style="display:block;font-size:13px;color:#475467">' + money(d.tien) + 'đ</span>' : '') + '</span>') + '</div>';
  }).join(''));
}
/* Món kho chưa có để trừ: tối đa hai dòng, bấm mới mở đủ, đơn nhiều món không đẩy nút đi xa. */
function bsiChoHang(ds) {
  ds = ds || [];
  if (!ds.length) return '';
  var vo = 'data-bsichohang="1" style="margin-top:8px;padding:9px 11px;border-radius:10px;background:#fffaeb;color:#b45309;font-size:13.5px;line-height:1.5"';
  if (ds.length < 3) return '<div ' + vo + '>Kho chưa đủ: ' + h(ds.join(', ')) + '. Hàng về là máy tự trừ.</div>';
  return '<details ' + vo + '><summary style="min-height:44px;cursor:pointer">Kho chưa đủ ' + ds.length + ' món: ' + h(ds[0]) + ' và ' + (ds.length - 1) + ' món nữa</summary>' +
    ds.map(function (x) { return '<div style="padding:4px 0">' + h(x) + '</div>'; }).join('') + '<div style="padding:4px 0">Hàng về là máy tự trừ.</div></details>';
}
/* v1255 (anh Việt 30/12/2026): đơn sỉ dưới mức miễn phí thì cộng phí giao. Đơn đặt trước luật này (phi_tt rỗng) không hiện gì. */
function bsiDongPhi(r) {
  if (!r.phi_tt) return '';
  return sddDongXem('Tiền hàng', money(r.tien_hang) + 'đ') + sddDongXem('Phí giao', '<span data-bsiphitt="' + h(r.phi_tt) + '">' +
    (r.phi_tt === 'co_phi' ? money(r.phi_giao) + 'đ' : r.phi_tt === 'mien_phi' ? 'Miễn phí' : '<b style="color:#b42318">Chưa có, hãng giao chưa báo được</b>') + '</span>');
}
/* Sales điền hoặc đổi phí giao. Mở ra là máy tra sẵn theo địa chỉ của đơn. */
function bsiSheetPhi(r) {
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Phí giao ' + h(r.ma) + '</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5">Tiền hàng ' + money(r.tien_hang) + 'đ, đã gồm VAT. Phí cộng vào tổng đơn, mã QR và hoá đơn.</div>' +
    '<label style="display:block;font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px" for="bsiPhi">Phí giao (đ)</label>' +
    '<input class="nt" id="bsiPhi" data-oso="tien" inputmode="numeric" value="' + (r.phi_tt === 'chua_ro' ? '' : +r.phi_giao || 0) + '" style="min-height:46px;font-size:16px;padding:0 12px;width:100%;box-sizing:border-box">' +
    '<div id="bsiPhiGhi" style="font-size:13px;color:#475467;line-height:1.5;margin-top:6px">Đang tra phí theo địa chỉ của đơn...</div>' +
    '<button class="btn" data-bsiphiok="1" style="margin:12px 0 0">Lưu phí giao</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  var o = ov.querySelector('#bsiPhi'), ghi = ov.querySelector('#bsiPhiGhi'), da = false;
  o.addEventListener('input', function () { da = true; });
  api('vagabond.si_phi_giao.goi_y', { name: r.name }).then(function (g) {
    if (!ov.isConnected) return;
    ghi.textContent = g.trang_thai === 'mien_phi' ? 'Đơn từ ' + money(g.nguong) + 'đ nên được miễn phí giao.' :
      g.phi != null ? 'Hãng giao báo ' + money(g.phi) + 'đ theo quãng đường.' : 'Hãng giao chưa báo được phí cho địa chỉ này. Điền số đã thoả thuận với quán.';
    if (!da && r.phi_tt === 'chua_ro' && g.phi != null) o.value = g.phi;
  }).catch(function () { if (ov.isConnected) ghi.textContent = 'Chưa tra được phí. Điền số đã thoả thuận với quán.'; });
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-bsiphiok]');
    if (!t) return;
    var so = String(o.value).replace(/[^0-9]/g, '');
    if (!so) { toast('Điền phí giao. Không thu phí thì điền 0.', 3500); return; }
    t.disabled = true;
    var ok = await bsiGoi('vagabond.si_phi_giao.dat_phi', { name: r.name, phi: so }, 'Đã lưu phí giao ' + r.ma, r);
    if (ok) ov.remove(); else t.disabled = false;
  });
}
/* Khối THANH TOÁN: cách trả đứng đầu, vì đơn công nợ và đơn chờ chuyển khoản làm hai việc khác nhau. */
function bsiKhoiTien(r) {
  if (r.tong == null) return '';
  var keToan = !!r.la_ke_toan;
  return sddKhoi('THANH TOÁN', sddDongXem('Cách trả', '<b data-bsicachtra="1">' + (r.tra_truoc ? 'Chuyển khoản trước khi giao' : 'Công nợ, hạn 15 ngày') + '</b>') +
    bsiDongPhi(r) + sddDongXem('Tổng đơn', '<b data-bsitong="1">' + money(r.tong) + 'đ</b>') + sddDongXem('Trong đó VAT', money(r.vat) + 'đ') +
    sddDongXem('Còn phải thu', r.tra_truoc && r.trang_thai !== 'da_huy' ? '<b data-bsiconlai="1" style="color:' + (r.con_lai > 0 ? '#b45309' : '#15803d') + '">' + money(r.con_lai) + 'đ</b>' : '') +
    (r.phieu || []).map(function (p, i) {
      var cho = p.docstatus === 0;
      return '<div data-bsipe="' + h(p.name) + '" style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 0;border-top:1px solid #f2f4f7;font-size:14.5px;min-height:44px">' +
        '<span>Chuyển khoản ' + h(bsiDdMm(p.ngay)) + '<br><span style="color:' + (cho ? '#0369a1' : '#15803d') + ';font-size:13px">' + (cho ? 'Chờ kế toán ghi sổ' : 'Đã ghi sổ') + '</span></span>' +
        '<span style="text-align:right"><b>' + money(p.so_tien) + 'đ</b>' + (cho && keToan ? '<br><label class="btn gh" style="margin:4px 0 0;min-height:44px;padding:10px 12px;font-size:13px;display:inline-block;box-sizing:border-box">Đính giấy báo Có, ghi sổ<input type="file" accept="image/*,application/pdf" data-bsighiso="' + i + '" style="display:none"></label>' : '') + '</span></div>';
    }).join('') +
    sddDongXem('Hoá đơn', r.hoa_don ? h(r.hoa_don) + (r.han_no ? ' · hạn trả ' + h(bsiDdMm(r.han_no)) : '') : '') +
    bsiChoHang(r.cho_hang) +
    (r.phi_tt && r.xep_duoc ? '<button type="button" class="btn gh" data-bsiphi="1" style="margin:8px 0 0;width:100%;min-height:44px">' + (r.phi_tt === 'chua_ro' ? 'Điền phí giao' : 'Đổi phí giao') + '</button>' : '') +
    (r.trang_thai === 'cho_tt' && r.xep_duoc && !(r.phieu || []).length ? '<button type="button" class="btn gh" data-bsicongno="1" style="margin:8px 0 0;width:100%;min-height:44px">Khách này trả công nợ</button>' : ''));
}
/* Thân chi tiết một đơn sỉ, dùng chung cho màn Đơn hàng và màn Đơn sỉ web. giao: khối GIAO HÀNG của nơi gọi. */
function bsiThanCt(r, giao) {
  var mo = r.trang_thai === 'cho_tt' || r.trang_thai === 'cho_giao';
  return giao + bsiKhoiNhan(r) + bsiKhoiMon(r) + bsiKhoiTien(r) +
    (r.tong != null && mo && !(r.phieu || []).length ? '<button type="button" class="btn gh" data-bsihuy="1" style="margin:16px 0 0;width:100%;min-height:44px;border:1.5px solid #f04438;color:#d92d20">Huỷ đơn chưa giao</button>' : '');
}
/* Nối mọi nút của thân chi tiết và nút chính. hop: phần tử chứa. */
function bsiNoiCt(hop, r) {
  hop.addEventListener('click', function (e) {
    var co = function (k) { return e.target.closest('[data-bsi' + k + ']'); };
    if (co('huy')) return bsiSheetHuy(r);
    if (co('doilich') || co('xep')) return bsiSheetLich(r);
    if (co('diachi')) return bsiDoiDiaChi(r);
    if (co('phancong')) return bsiPhanCong(r);
    if (co('congno')) return bsiSangCongNo(r);
    if (co('phi')) return bsiSheetPhi(r);
    if (co('giao')) return bsiSheetGiao(r);
    if (co('qr')) return bsiSheetQr(r);
  });
  hop.querySelectorAll('[data-bsighiso]').forEach(function (inp) {
    inp.addEventListener('change', async function () {
      var p = r.phieu[+inp.getAttribute('data-bsighiso')];
      var anh = await bsiDocAnh(inp.files && inp.files[0]);
      if (!anh) { toast('Chưa đọc được tệp. Chọn lại ảnh hoặc PDF giấy báo Có.', 4000); return; }
      await bsiGoi('vagabond.banh_si.ghi_so_phieu', { name: r.name, phieu: p.name, anh: JSON.stringify([anh]) }, 'Đã ghi sổ phiếu ' + p.name, r);
    });
  });
}
/* Quán thuộc hệ công nợ mà hồ sơ chưa bật (anh Việt 30/12/2026): bật một lần ở ngay đơn, cùng công tắc Trả cuối kỳ của Khách sỉ web. */
async function bsiSangCongNo(r) {
  if (!await confirmSheet(r.khach + ' trả công nợ?', 'Mọi đơn đang chờ chuyển khoản của quán và các đơn sau đều thành đơn công nợ, hạn 15 ngày từ ngày xuất hoá đơn. Không chờ chuyển khoản nữa.', 'Chuyển sang công nợ')) return;
  await bsiGoi('vagabond.banh_si.luu_khach', { khach: r.ma_khach, cuoi_ky: 1 }, 'Đã chuyển sang công nợ', r);
}
function bsiDoiDiaChi(r) {
  var g = r.giao || {}, con = vgbManNay();
  var p = { ten: '', dia_chi: g.dia_chi, phuong: g.phuong, lat: g.lat, lng: g.lng, ten_nhan: g.nguoi_nhan, sdt_nhan: g.sdt_nhan };
  htkCss();
  htkSoDiaChi(r.ma_khach, p, function () {
    if (p.ma_dia_chi && con()) bsiGoi('vagabond.si_van_don.dat_dia_chi', { name: r.name, ma_dia_chi: p.ma_dia_chi }, 'Đã lưu địa chỉ giao', r);
  });
}
async function bsiPhanCong(r) {
  var con = vgbManNay(), v = null;
  busy(true);
  try { v = (await api('vagabond.van_don.danh_sach', { ngay: bsiNgayHen(r) }) || []).filter(function (x) { return x.name === r.van_don.name; })[0]; }
  catch (e) { busy(false); if (con()) toast(errMsg(e), 6000); return; }
  busy(false);
  if (con()) vdChonShipper(r.van_don.name, v, function () { bsiVeLai(r); });
}
function bsiSheetLich(r) {
  var mac = r.ngay_xn || r.ngay_muon || today();
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">' + (r.ngay_xn ? 'Dời ngày giao ' : 'Chốt ngày giao ') + h(r.ma) + '</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5">Khách muốn nhận ' + h(bsiNhanNgay(r.ngay_muon, today())).toLowerCase() + '. Chọn ngày Bếp làm kịp.</div>' +
    '<label style="display:block;font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px" for="bsiNgayXn">Ngày giao xác nhận</label>' +
    '<input type="date" class="nt" id="bsiNgayXn" min="' + h(today()) + '" value="' + h(mac) + '" style="min-height:44px;font-size:16px;width:100%;box-sizing:border-box">' +
    '<div id="bsiLichGhi" style="font-size:13px;color:#475467;line-height:1.5;margin-top:6px"></div>' +
    '<button class="btn" data-bsilichok="1" style="margin:12px 0 0">Lưu ngày giao</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  var o = ov.querySelector('#bsiNgayXn'), ghi = ov.querySelector('#bsiLichGhi');
  var veGhi = function () {
    ghi.textContent = o.value && o.value !== r.ngay_muon ?
      'Khác ngày khách muốn: khách đồng ý trong tài khoản rồi đơn mới tính là đã chốt. Nhắn khách qua Zalo để khách vào xem.' :
      'Trùng ngày khách muốn: đơn chốt ngay.';
    ghi.textContent += ' Đổi ngày giao thì ngày Bếp làm về trước ngày giao 1 ngày.';
  };
  o.addEventListener('input', veGhi); veGhi();
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-bsilichok]');
    if (!t) return;
    if (!o.value) { toast('Chọn ngày giao.', 3000); return; }
    t.disabled = true;
    var ok = await bsiGoi('vagabond.banh_si.xep_lich', { name: r.name, ngay: o.value }, 'Đã lưu ngày giao ' + bsiDdMm(o.value), r);
    if (ok) ov.remove(); else t.disabled = false;
  });
}

/* Nút chính dính đáy theo trạng thái (2b.8). Bếp không có nút. */
function bsiNutChinh(r) {
  if (r.tong == null || r.trang_thai === 'da_giao' || r.trang_thai === 'da_huy') return '';
  if (r.trang_thai === 'cho_tt') return '<button class="btn" id="bsiChinh" data-bsiqr="1" style="margin:0">Chờ chuyển khoản ' + money(r.con_lai) + 'đ</button>';
  if (r.lich === 'cho_xep' && r.xep_duoc) return '<button class="btn" id="bsiChinh" data-bsixep="1" style="margin:0">Chốt ngày giao</button>';
  if (r.lich && r.lich !== 'da_chot') return '<button class="btn" id="bsiChinh" disabled data-bsicho="1" style="margin:0">' + h(r.lich_nhan) + '</button>';
  if (r.loi_giao) return '<button class="btn" id="bsiChinh" disabled data-bsicho="1" style="margin:0">Chờ kế toán ghi sổ phiếu chuyển khoản</button>';
  return '<button class="btn" id="bsiChinh" data-bsigiao="1" style="margin:0">Giao hàng và xuất hoá đơn</button>';
}

async function scrDonSiWebCt() {
  var tieuDe = 'Chi tiết đơn sỉ web';
  if (!coQuyenBsiXem() || !bsiMo) { go(scrDonSiWeb, true); return; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn...</div></div>');
  var r;
  try { r = await api('vagabond.banh_si.xem_don', { name: bsiMo }); }
  catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Bấm quay lại rồi mở lại đơn.</div></div>'); return; }
  r.lai = function () { go(scrDonSiWebCt, true); };
  var html = '<div data-bsict="' + h(r.name) + '" style="padding:4px 14px 18px">' +
    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">' + sddHangMa(r.ma, 'Đặt ' + h(sddGioGon(String(r.dat_luc || '').slice(11, 16)) + ' ' + bsiDdMm(r.dat_luc))) + bsiChip(r) + '</div>' +
    '<div style="display:flex;align-items:center;gap:10px;margin-top:8px">' + bsiLogo(r.logo) + '<div style="font-size:18px;font-weight:800;flex:1;min-width:0;overflow-wrap:anywhere">' + h(r.khach) + '</div></div>' +
    bsiThanCt(r, bsiKhoiGiao(r)) +
    (r.tong == null ? '<div style="font-size:13px;color:#475467;margin-top:12px">Bếp xem món và số lượng để lên kế hoạch. Giao hàng do Sales, cửa hàng hoặc kho bấm.</div>' : '') + '</div>';
  bsiNoiCt(frame(tieuDe, html, { footer: bsiNutChinh(r) }), r);
  /* Chân màn nằm ngoài phần thân mà frame trả về. */
  var chinh = document.getElementById('bsiChinh');
  if (chinh) chinh.onclick = function (e) {
    e.stopPropagation();
    if (chinh.hasAttribute('data-bsigiao')) bsiSheetGiao(r);
    else if (chinh.hasAttribute('data-bsixep')) bsiSheetLich(r);
    else if (chinh.hasAttribute('data-bsiqr')) bsiSheetQr(r);
  };
}

/* ---------------- Khách sỉ web: đăng ký, khách, giá riêng */

var bsiKhTab = 'dk';
var bsiDkTt = 'Chờ duyệt';
var bsiKhTim = '';
var bsiKhMo = '';

function bsiTheDk(r) {
  var m = r.trang_thai === 'Chờ duyệt' ? BSI_MAU.cho_tt : r.trang_thai === 'Đã duyệt' ? BSI_MAU.da_giao : BSI_MAU.da_huy;
  return '<div class="card" data-bsidk="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="padding:12px 13px;cursor:pointer;min-height:44px">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px"><b style="font-size:15.5px">' + h(r.ten_quan) + '</b>' +
    '<span style="background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700;white-space:nowrap">' + h(r.trang_thai) + '</span></div>' +
    /* v769 (#704): chip nhu cầu quán chọn trên trang Bánh sỉ; quán xin thử bánh tô vàng để Sales gọi trước. */
    (r.nhu_cau ? '<span data-bsinc="1" style="display:inline-block;margin-top:5px;background:' + (r.nhu_cau === 'Thử bánh' ? '#fef3c7;color:#92400e' : '#f2f4f7;color:#475467') +
      ';border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700">' + h(r.nhu_cau) + '</span>' : '') +
    '<div style="font-size:13px;color:#475467;margin-top:2px">' + h(r.loai_hinh) + ' · ' + h(r.luong_tuan) + '/tuần</div>' +
    '<div style="font-size:13px;margin-top:2px"><a href="tel:' + h(r.sdt) + '">' + h(r.sdt) + '</a>' + (r.mst ? ' · MST ' + h(r.mst) : '') + ' · ' + h(bsiDdMm(r.luc)) + '</div>' +
    (r.ten_khach ? '<div style="font-size:12.5px;color:#15803d;margin-top:3px">Đã gắn khách ' + h(r.ten_khach) + '</div>' : '') +
    (r.xu_ly ? '<div style="font-size:12.5px;color:#475467;margin-top:3px">' + h(r.xu_ly) + '</div>' : '') + '</div>';
}
function bsiTheKhach(r) {
  return '<div class="card" data-bsikh="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="padding:12px 13px;cursor:pointer;min-height:44px">' +
    '<div style="display:flex;align-items:center;gap:10px">' + bsiLogo(r.logo) +
    '<b style="font-size:15.5px;flex:1;min-width:0">' + h(r.customer_name || r.name) + '</b>' +
    (r.vgb_si_cuoi_ky ? '<span style="background:#e0f2fe;color:#075985;border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700">Cuối kỳ 15 ngày</span>' :
      '<span style="background:#f2f4f7;color:#475467;border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700">Trả trước</span>') + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px">Zalo ' + h(r.vgb_si_sdt || 'chưa có') + (r.tax_id ? ' · MST ' + h(r.tax_id) : '') + '</div>' +
    /* v890: quán luôn có giá từ bảng (bảng của quán hoặc bảng quán mới); dòng này nói bảng nào và số món có giá hợp đồng. */
    '<div style="font-size:13px;margin-top:2px;color:#475467">Bảng giá: <b>' + h(r.bac || 'chưa có bảng nào') + '</b>' +
    (r.so_mon ? ' · <span style="color:#15803d">' + r.so_mon + ' món giá hợp đồng</span>' : '') + '</div></div>';
}
function bsiCongTac(k, nhan, giai, bat) {
  return '<button data-bsict="' + k + '" aria-pressed="' + (bat ? 'true' : 'false') + '" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;padding:8px 0;background:none;border:none;text-align:left;cursor:pointer">' +
    '<span style="flex:1"><b style="font-size:14.5px">' + h(nhan) + '</b><div style="font-size:13px;color:#667085">' + h(giai) + '</div></span>' +
    '<span style="width:46px;height:28px;border-radius:999px;background:' + (bat ? '#0d9488' : '#d0d5dd') + ';position:relative;flex:none"><i style="position:absolute;top:3px;left:' + (bat ? '21px' : '3px') + ';width:22px;height:22px;border-radius:50%;background:#fff"></i></span></button>';
}

function bsiSheetDuyet(r) {
  var cach = 'moi', khach = null, datWeb = true, cuoiKy = false;
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 4px">Duyệt ' + h(r.ten_quan) + '</div>' +
    '<div style="font-size:13px;color:#475467">' + h(r.loai_hinh) + ' · ' + h(r.sdt) + (r.mst ? ' · MST ' + h(r.mst) : '') + '</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Hồ sơ khách</div><div id="bsiCach"></div><div id="bsiCachThan" style="margin-top:8px"></div>' +
    '<div id="bsiCt" style="margin-top:8px"></div>' +
    '<button class="btn" data-bsiduyetok="1" style="margin:12px 0 0">Duyệt và mở đặt sỉ</button>' +
    '<button class="btn gh" data-bsituchoi="1" style="margin-top:9px;border:1.5px solid #f04438;color:#d92d20">Từ chối</button>');
  function ve() {
    ov.querySelector('#bsiCach').innerHTML = kmHangChip([['moi', 'Tạo khách mới'], ['co', 'Gắn khách có sẵn']].map(function (c) {
      return posChipNut('data-bsicach="' + c[0] + '"', c[1], cach === c[0], false, '#0d9488');
    }).join(''));
    ov.querySelector('#bsiCachThan').innerHTML = cach === 'moi' ?
      '<input class="nt" id="bsiTenMoi" maxlength="140" value="' + h(r.ten_quan) + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box">' +
      '<div style="font-size:12px;color:#98a2b3;margin-top:4px">Nhóm Khách sỉ B2B, mã khách máy tự đặt. MST lấy theo đăng ký.</div>' :
      '<button class="card" data-bsichonkh="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;margin:0;padding:10px 12px;min-height:48px;text-align:left;cursor:pointer">' + bsiLogo(khach && khach.logo) + '<span style="flex:1"><b>' +
      h(khach ? (khach.customer_name || khach.name) : 'Chọn khách') + '</b><div style="font-size:12px;color:#98a2b3">' + h(khach ? khach.name + (khach.tax_id ? ' · MST ' + khach.tax_id : '') : 'Tìm theo tên, mã, MST, số điện thoại') + '</div></span><span>›</span></button>';
    ov.querySelector('#bsiCt').innerHTML = bsiCongTac('web', 'Đặt sỉ trên web', 'Khách đăng nhập bằng số ' + r.sdt + ' qua mã Zalo hoặc WhatsApp', datWeb) +
      bsiCongTac('ky', 'Trả cuối kỳ 15 ngày', 'Bật: hoá đơn ghi công nợ hạn 15 ngày. Tắt: chuyển khoản trước khi giao', cuoiKy);
  }
  ve();
  ov.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-bsicach]');
    if (t) { cach = t.getAttribute('data-bsicach'); ve(); return; }
    t = e.target.closest('[data-bsict]');
    if (t) { if (t.getAttribute('data-bsict') === 'web') datWeb = !datWeb; else cuoiKy = !cuoiKy; ve(); return; }
    if (e.target.closest('[data-bsichonkh]')) {
      bsiSheetTimKhach(function (x) { khach = x; ve(); });
      return;
    }
    if (e.target.closest('[data-bsituchoi]')) { ov.remove(); bsiSheetTuChoi(r); return; }
    t = e.target.closest('[data-bsiduyetok]');
    if (!t) return;
    var args = { name: r.name, dat_web: datWeb ? 1 : 0, cuoi_ky: cuoiKy ? 1 : 0 };
    if (cach === 'co') {
      if (!khach) { toast('Chọn khách có sẵn để gắn.', 3000); return; }
      args.khach = khach.name;
    } else {
      args.ten_khach = (ov.querySelector('#bsiTenMoi').value || '').trim();
      if (args.ten_khach.length < 2) { toast('Điền tên khách.', 3000); return; }
    }
    t.disabled = true;
    var ok = await bsiGoi('vagabond.banh_si.duyet', args, 'Đã duyệt ' + r.ten_quan + '. Khai giá riêng để khách thấy món.', null);
    if (ok) { ov.remove(); bsiKhMo = ok.khach; go(scrGiaSi); } else t.disabled = false;
  });
}
/* v1101 (anh Việt 27/12/2026): Sales thêm quán sỉ ngay ở màn Khách sỉ web, cùng các ô của form trang
   Bánh sỉ (mã trùng banh_si.LOAI_HINH, LUONG, ca kiểm chốt). Gửi xong mở tiếp sheet Duyệt của quán đó.
   Màn con của scrKhachSiWeb: thêm quán. */
var BSI_LOAI_HINH = [['cafe', 'Quán cà phê'], ['khach_san', 'Khách sạn'], ['nha_hang', 'Nhà hàng'], ['khac', 'Khác']];
var BSI_LUONG = [['duoi_50', 'Dưới 50 cái'], ['50_200', '50 - 200 cái'], ['tren_200', 'Trên 200 cái']];
function bsiMaLanGui() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
  return 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, function () { return (Math.random() * 16 | 0).toString(16); });
}
function bsiSheetThemQuan() {
  var f = { loai_hinh: '', luong: '' }, ma = bsiMaLanGui();
  var o = function (id, nhan, goiY, them) {
    return '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">' + nhan + '</div>' +
      '<input class="nt" id="' + id + '" ' + (them || '') + ' placeholder="' + h(goiY) + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box">';
  };
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 4px">Thêm quán sỉ</div>' +
    '<div style="font-size:13px;color:#475467">Điền như quán tự đăng ký ở trang Bánh sỉ. Gửi xong chọn gắn khách có sẵn hay tạo khách mới, rồi duyệt.</div>' +
    o('bsiTqTen', 'Tên quán hoặc công ty', 'Ví dụ: Cà phê Góc Phố', 'maxlength="140"') +
    o('bsiTqSdt', 'Số di động có Zalo của quán', 'Số này dùng để quán đăng nhập đặt sỉ', 'type="tel" inputmode="tel" data-khong-ngan="số điện thoại" maxlength="20"') +
    o('bsiTqMst', 'Mã số thuế <span style="font-weight:400;color:#667085">(nếu quán lấy hoá đơn công ty)</span>', 'Ví dụ: 0312345678', 'inputmode="numeric" data-khong-ngan="mã số thuế" maxlength="14"') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Loại hình</div><div id="bsiTqLh"></div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Lượng bánh mỗi tuần</div><div id="bsiTqLg"></div>' +
    '<button class="btn" data-bsitqok="1" style="margin:14px 0 0">Thêm quán và duyệt</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  function ve() {
    ov.querySelector('#bsiTqLh').innerHTML = kmHangChip(BSI_LOAI_HINH.map(function (c) { return posChipNut('data-bsitqlh="' + c[0] + '"', c[1], f.loai_hinh === c[0], false, '#0d9488'); }).join(''));
    ov.querySelector('#bsiTqLg').innerHTML = kmHangChip(BSI_LUONG.map(function (c) { return posChipNut('data-bsitqlg="' + c[0] + '"', c[1], f.luong === c[0], false, '#0d9488'); }).join(''));
  }
  ve();
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-bsitqlh]');
    if (t) { f.loai_hinh = t.getAttribute('data-bsitqlh'); ve(); return; }
    t = e.target.closest('[data-bsitqlg]');
    if (t) { f.luong = t.getAttribute('data-bsitqlg'); ve(); return; }
    t = e.target.closest('[data-bsitqok]');
    if (!t) return;
    var gui = { ten_quan: ov.querySelector('#bsiTqTen').value.trim(), sdt: ov.querySelector('#bsiTqSdt').value.trim(),
      mst: ov.querySelector('#bsiTqMst').value.trim(), loai_hinh: f.loai_hinh, luong: f.luong };
    if (gui.ten_quan.length < 2) { toast('Điền tên quán.', 3000); return; }
    if (!gui.sdt) { toast('Điền số di động có Zalo của quán.', 3000); return; }
    if (!gui.loai_hinh || !gui.luong) { toast('Chọn loại hình và lượng bánh mỗi tuần.', 3000); return; }
    t.disabled = true;
    var r = await bsiGoi('vagabond.banh_si.them_quan', { du_lieu: JSON.stringify(gui), ma_lan_gui: ma }, null, null);
    if (!r) { t.disabled = false; return; }
    ov.remove();
    toast(r.da_co ? 'Số này đã có đăng ký chờ duyệt, mở đăng ký đó.' : 'Đã thêm ' + r.ten_quan + '. Duyệt để mở đặt sỉ.', 3600);
    bsiDkTt = 'Chờ duyệt'; bsiKhTab = 'dk';
    go(scrKhachSiWeb, true);
    bsiSheetDuyet(r);
  });
  return ov;
}
/* v1101 (anh Việt 27/12/2026 hỏi có cần hồ sơ như GPKD): tải giấy phép kinh doanh của quán, không bắt buộc.
   Màn con của scrGiaSi: tải giấy phép kinh doanh. Dùng ô tải tệp chung (nén ảnh), máy chủ tự đặt tên tệp. */
function bsiSheetGpkd(k) {
  tdkXoaHet();
  var tuy = { nhan: '📎 Chụp hoặc chọn giấy phép', goi_y: 'Ảnh hoặc PDF. Tên tệp tự đặt theo tên quán để dễ tìm khi sao lưu.' };
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 4px">Giấy phép kinh doanh</div>' +
    '<div style="font-size:13px;color:#475467;margin-bottom:10px">' + h(k.customer_name || k.name) + '. Không bắt buộc; quán trả cuối kỳ 15 ngày nên có bản chụp.</div>' +
    (k.vgb_si_gpkd ? '<button class="btn gh" data-bsigpkdxem="1" style="margin:0 0 10px">Xem giấy phép đang lưu</button>' : '') +
    tdkKhoi('bsiGpkd', tuy) +
    '<button class="btn" data-bsigpkdluu="1" style="margin:14px 0 0">' + (k.vgb_si_gpkd ? 'Lưu giấy phép mới' : 'Lưu giấy phép') + '</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  tdkNoi(ov, 'bsiGpkd', tuy);
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    if (e.target.closest('[data-bsigpkdxem]')) { window.open(k.vgb_si_gpkd, '_blank', 'noopener'); return; }
    var t = e.target.closest('[data-bsigpkdluu]');
    if (!t) return;
    var ds = tdkDs('bsiGpkd');
    if (!ds.length) { toast('Chụp hoặc chọn giấy phép trước.', 3000); return; }
    t.disabled = true;
    var r = await bsiGoi('vagabond.banh_si.luu_gpkd', { khach: k.name, ds_url: JSON.stringify(ds) }, 'Đã lưu giấy phép kinh doanh', scrGiaSi);
    if (r) ov.remove(); else t.disabled = false;
  });
  return ov;
}
/* v1101 (anh Việt 27/12/2026): "nhiều người đặt hàng phụ trách cho công ty đó". Mỗi dòng một người: tên và số
   di động có Zalo; số nào cũng đăng nhập trang Bánh sỉ đặt cho quán, đơn ghi tên người đặt.
   Màn con của scrGiaSi: người đặt hàng của quán. */
function bsiTomNguoi(ds) {
  ds = ds || [];
  if (!ds.length) return 'Chưa có số nào, quán chưa đăng nhập đặt được';
  var dong = ds.slice(0, 2).map(function (n) { return h((n.ten || 'Chưa ghi tên') + (n.chuc_vu ? ' (' + n.chuc_vu + ')' : '') + ' · ' + n.sdt); });
  if (ds.length > 2) dong[1] = h(ds[1].ten || 'Chưa ghi tên') + ' và ' + (ds.length - 2) + ' người nữa, bấm để xem';
  return dong.join('<br>');
}
function bsiSheetNguoiDat(k, dsGoc) {
  var ds = (dsGoc || []).map(function (n) { return { ten: n.ten || '', chuc_vu: n.chuc_vu || '', sdt: n.sdt || '' }; });
  if (!ds.length) ds.push({ ten: '', chuc_vu: '', sdt: '' });
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 4px">Người đặt hàng</div>' +
    '<div style="font-size:13px;color:#475467">' + h(k.customer_name || k.name) + '. Mỗi người một số di động có Zalo: số nào cũng đăng nhập trang Bánh sỉ đặt cho quán, đơn ghi tên người đặt.</div>' +
    '<div id="bsiNdDs"></div>' +
    '<button class="btn gh" data-bsindthem="1" style="margin:12px 0 0">＋ Thêm người đặt</button>' +
    '<button class="btn" data-bsindluu="1" style="margin:12px 0 0">Lưu người đặt hàng</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  function doc() {
    ov.querySelectorAll('[data-bsindi]').forEach(function (d) {
      var i = +d.getAttribute('data-bsindi');
      ds[i] = { ten: d.querySelector('[data-o="ten"]').value, chuc_vu: d.querySelector('[data-o="cv"]').value, sdt: d.querySelector('[data-o="sdt"]').value };
    });
  }
  function ve() {
    ov.querySelector('#bsiNdDs').innerHTML = ds.map(function (n, i) {
      return '<div data-bsindi="' + i + '" style="display:grid;grid-template-columns:1fr 44px;gap:8px;align-items:end;padding:10px 0;border-bottom:1px solid #eef0f3">' +
        '<div><div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:6px">Người ' + (i + 1) + (i === 0 ? ' (số chính)' : '') + '</div>' +
        '<input class="nt" data-o="ten" maxlength="80" placeholder="Tên người phụ trách" value="' + h(n.ten) + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box;margin-bottom:8px">' +
        '<input class="nt" data-o="cv" maxlength="60" placeholder="Chức vụ (nếu có)" value="' + h(n.chuc_vu) + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box;margin-bottom:8px">' +
        '<input class="nt" data-o="sdt" type="tel" inputmode="tel" data-khong-ngan="số điện thoại" maxlength="20" placeholder="Số di động có Zalo" value="' + h(n.sdt) + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
        '<button class="btn gh" data-bsindxoa="' + i + '" aria-label="Bỏ người ' + (i + 1) + '" style="margin:0;width:44px;min-height:44px;padding:0">✕</button></div>';
    }).join('');
  }
  ve();
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    if (e.target.closest('[data-bsindthem]')) { doc(); ds.push({ ten: '', chuc_vu: '', sdt: '' }); ve(); return; }
    var t = e.target.closest('[data-bsindxoa]');
    if (t) { doc(); ds.splice(+t.getAttribute('data-bsindxoa'), 1); ve(); return; }
    t = e.target.closest('[data-bsindluu]');
    if (!t) return;
    doc();
    var gui = ds.filter(function (n) { return n.ten.trim() || n.chuc_vu.trim() || n.sdt.trim(); });
    if (gui.some(function (n) { return !n.sdt.trim(); })) { toast('Điền số di động cho từng người, hoặc bấm ✕ bỏ dòng đó.', 3600); return; }
    t.disabled = true;
    var r = await bsiGoi('vagabond.banh_si.luu_nguoi_dat', { khach: k.name, ds: JSON.stringify(gui) }, 'Đã lưu người đặt hàng', scrGiaSi);
    if (r) ov.remove(); else t.disabled = false;
  });
  return ov;
}
function bsiSheetTimKhach(onChon) {
  var ds = [], tre = null;
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Gắn khách có sẵn</b><div class="x">&times;</div></div>' +
    '<div style="padding:10px 14px 4px"><input class="nt" id="bsiTkTim" placeholder="Gõ tên, mã khách, MST hoặc số điện thoại..." style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div><div class="shl"></div>';
  var lst = box.querySelector('.shl');
  function ve() {
    lst.innerHTML = ds.length ? ds.map(function (x) {
      return '<div class="shi" data-bsikhchon="' + h(x.name) + '">' + bsiLogo(x.logo) + '<span style="flex:1;min-width:0">' + h(x.customer_name || x.name) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.name) + (x.tax_id ? ' · MST ' + h(x.tax_id) : '') + (x.mobile_no ? ' · ' + h(x.mobile_no) : '') +
        (x.customer_group ? ' · ' + h(x.customer_group) : '') + '</div></span></div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy khách. Chọn "Tạo khách mới".</div></div>';
  }
  async function tai(q) {
    try { ds = (await api('vagabond.banh_si.tim_khach', { tu_khoa: q || '' })) || []; } catch (e) { ds = []; }
    ve();
  }
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('#bsiTkTim');
  inp.oninput = function () { if (tre) clearTimeout(tre); tre = setTimeout(function () { tai(inp.value); }, 260); };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = function (e) {
    var r = e.target.closest('[data-bsikhchon]'); if (!r) return;
    var x = ds.filter(function (y) { return y.name === r.getAttribute('data-bsikhchon'); })[0];
    dong(); if (x) onChon(x);
  };
  tai('');
  return ov;
}
function bsiSheetTuChoi(r) {
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Từ chối ' + h(r.ten_quan) + '</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:8px 0 6px">Lý do (bắt buộc)</div>' +
    '<textarea class="nt" id="bsiLyDoTc" rows="2" maxlength="300" placeholder="Ví dụ: ngoài khu vực giao, đã gọi báo khách"></textarea>' +
    '<button class="btn" data-bsitcok="1" style="margin:12px 0 0;background:#fff;border:2px solid #d92d20;color:#d92d20">Từ chối đăng ký</button>' +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-bsitcok]');
    if (!t) return;
    var lyDo = ov.querySelector('#bsiLyDoTc').value.replace(/\s+/g, ' ').trim();
    if (lyDo.length < 5) { toast('Ghi lý do từ chối.', 3000); return; }
    t.disabled = true;
    var ok = await bsiGoi('vagabond.banh_si.tu_choi', { name: r.name, ly_do: lyDo }, 'Đã từ chối ' + r.ten_quan, scrKhachSiWeb);
    if (ok) ov.remove(); else t.disabled = false;
  });
}

async function scrKhachSiWeb() {
  var tieuDe = 'Khách sỉ web';
  if (!coQuyenBsiSales()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Sales và giám đốc.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc...</div></div>');
  var conMan = vgbManNay(scrKhachSiWeb);
  var dk, kh;
  try {
    dk = await api('vagabond.banh_si.ds_dang_ky', { trang_thai: bsiKhTab === 'dk' ? bsiDkTt : '' });
    kh = await api('vagabond.banh_si.ds_khach', { tim: bsiKhTab === 'kh' ? bsiKhTim : '' });
  } catch (e) { if (!conMan()) return; frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Kiểm tra mạng rồi mở lại màn.</div></div>'); return; }
  if (!conMan()) return;
  var dem = dk.dem || {};
  /* Thanh công cụ chung (v534): hàng thẻ Đăng ký / Khách đang đặt, hàng trạng
     thái đăng ký có đếm, ô tìm khách ở thẻ Khách đang đặt. */
  var cc = { ma: 'bsikh', ho: [{ k: 'tab', chon: bsiKhTab, mau: '#0d9488', dem: { dk: dem['Chờ duyệt'] || 0, kh: (kh.rows || []).length },
    ds: [{ k: 'dk', ten: 'Đăng ký chờ duyệt', ic: '📝' }, { k: 'kh', ten: 'Khách đang đặt', ic: '🏢' }] }] };
  if (bsiKhTab === 'dk') cc.ho.push({ k: 'tt', chon: bsiDkTt, mau: '#4338ca', dem: dem, ds: (dk.trang_thai || []).map(function (t) { return { k: t, ten: t }; }) });
  else cc.tim = { gt: bsiKhTim, goiY: '🔎 Tìm tên khách, số Zalo, MST' };
  var html = dsCongCu(cc);
  if (bsiKhTab === 'dk') {
    var rows = dk.rows || [];
    html += rows.length ? rows.map(bsiTheDk).join('') : '<div class="card"><div class="emp" style="padding:24px"><div class="e1">📝</div><div>' +
      (bsiDkTt === 'Chờ duyệt' ? 'Chưa có quán nào chờ duyệt. Quán đăng ký ở trang Bánh sỉ, hoặc bấm Thêm quán để điền hộ quán.' : 'Không có đăng ký nào ở trạng thái này.') + '</div></div></div>';
  } else {
    var ks = kh.rows || [];
    html += ks.length ? ks.map(bsiTheKhach).join('') : '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🏢</div><div>' +
      (bsiKhTim ? 'Không có khách nào khớp ô tìm.' : 'Chưa có khách nào mở đặt sỉ trên web. Duyệt một đăng ký ở thẻ Đăng ký.') + '</div></div></div>';
  }
  if (!conMan()) return;
  var than = frame(tieuDe, (typeof vgbCapMan === 'function' ? vgbCapMan('BSIKH') : '') + html,
    { footer: '<button class="btn" id="bsiThemQuan" style="margin:0">＋ Thêm quán</button>' });
  var nutThem = document.getElementById('bsiThemQuan');
  if (nutThem) nutThem.onclick = bsiSheetThemQuan;
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'tab') bsiKhTab = k || 'dk';
    else if (ho === 'tt') bsiDkTt = k || 'Chờ duyệt';
    else if (ho === 'tim') bsiKhTim = k;
    go(scrKhachSiWeb, true);
  });
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-bsidk]');
    if (t) {
      var r = (dk.rows || []).filter(function (x) { return x.name === t.getAttribute('data-bsidk'); })[0];
      if (r && r.trang_thai === 'Chờ duyệt') bsiSheetDuyet(r);
      else if (r && r.khach) { bsiKhMo = r.khach; go(scrGiaSi); }
      return;
    }
    t = e.target.closest('[data-bsikh]');
    if (t) { bsiKhMo = t.getAttribute('data-bsikh'); go(scrGiaSi); }
  });
}

/* v890: giá riêng của quán là GIÁ HỢP ĐỒNG. Thấp hơn bảng mức sàn thì máy chủ để
   chờ Kế toán duyệt, quán trả giá bảng tới lúc duyệt (gia_si.gui_gia_hd). Số hợp
   đồng, ngày áp, ngày hết hạn là tuỳ chọn: để trống thì không gửi khoá đó. */
function bsiSheetGia(khach, mon, giaGoiY, coSan, san) {
  var ov = bsiMoSheet('<div style="display:flex;gap:10px;align-items:center">' + anhMon(mon.anh) + '<div><div style="font-size:17px;font-weight:700">' + h(mon.ten || mon.ma) + '</div>' +
    '<div style="font-size:13px;color:#667085">' + (mon.dvt ? h(mon.dvt) : '') + (mon.gia_bang ? (mon.dvt ? ' · ' : '') + 'giá bảng ' + money(mon.gia_bang) + 'đ' : '') + '</div></div></div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Giá hợp đồng cho quán này, đã gồm VAT</div>' +
    '<input class="nt" id="bsiGia" data-oso="tien" inputmode="numeric" value="' + h(giaGoiY ? String(giaGoiY) : '') + '" placeholder="Ví dụ 28000" style="height:50px;padding:0 12px;width:100%;box-sizing:border-box;font-size:20px;font-weight:700">' +
    (san ? '<div style="font-size:13px;color:#92400e;margin-top:6px">Thấp hơn ' + money(san) + 'đ (bảng mức sàn) thì chờ Kế toán duyệt; tới lúc duyệt quán trả giá bảng.</div>' : '') +
    (mon.goi_y ? '<div style="font-size:13px;color:#475467;margin-top:6px">Gợi ý: khách đã trả ' + money(mon.goi_y.gia) + 'đ ngày ' + h(bsiDdMm(mon.goi_y.ngay)) +
      (mon.goi_y.tu_ma ? ' (mã sỉ ' + h(mon.goi_y.tu_ma) + ')' : '') + ', hoá đơn ' + h(mon.goi_y.hoa_don) + '</div>' : '') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Số hợp đồng (không bắt buộc)</div>' +
    '<input class="nt" id="bsiSoHd" placeholder="Ví dụ HĐ 12/2026" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box">' +
    '<div style="display:flex;gap:8px;margin-top:10px"><label style="flex:1;font-size:13px;color:#475467">Áp dụng từ<input class="nt" id="bsiTu" type="date" style="height:46px;padding:0 8px;width:100%;box-sizing:border-box;margin-top:4px"></label>' +
    '<label style="flex:1;font-size:13px;color:#475467">Hết hạn<input class="nt" id="bsiDen" type="date" style="height:46px;padding:0 8px;width:100%;box-sizing:border-box;margin-top:4px"></label></div>' +
    '<div style="font-size:13px;color:#667085;margin-top:4px">Để trống: áp từ hôm nay, không hết hạn. Hết hạn thì quán về giá bảng.</div>' +
    '<button class="btn" data-bsigiaok="1" style="margin:12px 0 0">Lưu giá hợp đồng</button>' +
    (coSan ? '<button class="btn gh" data-bsibo="1" style="margin-top:9px;border:1.5px solid #f04438;color:#d92d20">Bỏ giá hợp đồng món này</button>' +
      '<div style="font-size:13px;color:#667085;margin-top:4px">Bỏ giá hợp đồng: quán vẫn đặt được món, trả giá bảng của quán.</div>' : '') +
    /* v899 (anh Việt 18/12): Ngừng bán tách khỏi Bỏ giá hợp đồng, món biến khỏi trang Bánh sỉ của quán dù bảng chung có giá. */
    (mon.dang_ban ? '<button class="btn gh" data-bsingung="1" style="margin-top:9px;border:1.5px solid #f04438;color:#d92d20">Ngừng bán món này cho quán</button>' +
      '<div style="font-size:13px;color:#667085;margin-top:4px">Ngừng bán: món không còn trên trang Bánh sỉ của quán, kể cả giá bảng. Bán lại ở mục Món đã ngừng bán.</div>' : '') +
    '<button class="btn gh" data-bsidong="1" style="margin-top:9px">Để sau</button>');
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-bsidong]')) { ov.remove(); return; }
    if (e.target.closest('[data-bsibo]')) {
      if (!(await confirmSheet('Bỏ giá hợp đồng ' + (mon.ten || mon.ma) + '?', 'Từ hôm nay quán trả giá theo bảng giá của quán. Đơn đã đặt giữ nguyên giá.', 'Bỏ giá hợp đồng', true))) return;
      var okb = await bsiGoi('vagabond.banh_si.bo_gia', { khach: khach, ma: mon.ma }, 'Đã bỏ giá hợp đồng ' + (mon.ten || mon.ma), scrGiaSi);
      if (okb) ov.remove();
      return;
    }
    if (e.target.closest('[data-bsingung]')) {
      if (!(await confirmSheet('Ngừng bán ' + (mon.ten || mon.ma) + ' cho quán?', 'Món biến khỏi trang Bánh sỉ của quán từ bây giờ, kể cả khi bảng giá chung có giá. Đơn đã đặt giữ nguyên. Bán lại được ở mục Món đã ngừng bán.', 'Ngừng bán', true))) return;
      var okn = await bsiGoi('vagabond.banh_si.ngung_ban', { khach: khach, ma: mon.ma }, 'Đã ngừng bán ' + (mon.ten || mon.ma) + ' cho quán', scrGiaSi);
      if (okn) ov.remove();
      return;
    }
    var t = e.target.closest('[data-bsigiaok]');
    if (!t) return;
    var g = String(ov.querySelector('#bsiGia').value || '').replace(/[^0-9]/g, '');
    if (!g || +g <= 0) { toast('Gõ giá là số tiền đồng.', 3000); return; }
    var ts = { khach: khach, ma: mon.ma, gia: g };
    var soHd = String(ov.querySelector('#bsiSoHd').value || '').trim(), tu = ov.querySelector('#bsiTu').value, den = ov.querySelector('#bsiDen').value;
    if (soHd) ts.so_hd = soHd;
    if (tu) ts.tu_ngay = tu;
    if (den) ts.den_ngay = den;
    t.disabled = true;
    var kq = await bsiGoi('vagabond.banh_si.luu_gia', ts, '', scrGiaSi);
    if (kq) {
      ov.remove();
      toast(kq.trang_thai === 'Chờ Kế toán duyệt' ? 'Đã gửi Kế toán duyệt giá ' + money(+g) + 'đ cho ' + (mon.ten || mon.ma) + '. Tới lúc duyệt quán trả giá bảng.' :
        'Đã lưu giá hợp đồng ' + money(+g) + 'đ cho ' + (mon.ten || mon.ma), 4000);
    } else t.disabled = false;
  });
}
function bsiSheetThemMon(khach) {
  var ds = [], tre = null;
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Thêm giá hợp đồng</b><div class="x">&times;</div></div>' +
    '<div style="padding:10px 14px 4px"><input class="nt" id="bsiMonTim" placeholder="Gõ tên hoặc mã món..." style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div><div class="shl"></div>';
  var lst = box.querySelector('.shl');
  function ve() {
    lst.innerHTML = ds.length ? ds.map(function (x) {
      return '<div class="shi" data-bsimon="' + h(x.name) + '">' + anhMon(x.image) + '<span style="flex:1;min-width:0">' + h(x.item_name || x.name) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.name) + (x.item_group ? ' · ' + h(x.item_group) : '') + '</div></span></div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy món đang bán nào.</div></div>';
  }
  async function tai(q) {
    try { ds = (await api('vagabond.banh_si.tim_mon', { tu_khoa: q || '' })) || []; } catch (e) { ds = []; }
    ve();
  }
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('#bsiMonTim');
  inp.oninput = function () { if (tre) clearTimeout(tre); tre = setTimeout(function () { tai(inp.value); }, 260); };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = function (e) {
    var r = e.target.closest('[data-bsimon]'); if (!r) return;
    var x = ds.filter(function (y) { return y.name === r.getAttribute('data-bsimon'); })[0];
    dong();
    if (x) bsiSheetGia(khach, { ma: x.name, ten: x.item_name, anh: x.image, dvt: x.stock_uom }, '', false, bsiSanMon[x.name] || 0);
  };
  tai('');
}

/* v890 màn Giá khách sỉ (ảnh duyet-2 anh Việt duyệt 17/12): bảng giá của quán (chip
   gán bảng), giá hợp đồng chờ hoặc bị trả lại, rồi giá quán đang trả từng món kèm
   chip nguồn (Hợp đồng, tên bảng). Máy chủ: banh_si.bang_gia, gia_si.gan_bac. */
var bsiSanMon = {};
function bsiDongGia(g, kq) {
  var c = gsNguon(g.nguon, g.nguon === 'bac' ? kq.bac : kq.bang_moi);
  var muc = (g.muc || []).length > 1 ? g.muc.slice(1).map(function (m) { return 'từ ' + m[0] + ' cái ' + money(m[1]) + 'đ'; }).join(', ') : '';
  return '<div data-bsigiamon="' + h(g.ma) + '" data-bsinguon="' + h(g.nguon || '') + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #eef0f3;min-height:44px;cursor:pointer">' + anhMon(g.anh) +
    '<div style="flex:1;min-width:0"><div style="font-weight:700;font-size:14.5px">' + h(g.ten) + '</div>' +
    '<div style="font-size:13px;color:#667085;margin-top:2px">' + gsChip(c) + (muc ? ' <span>' + h(muc) + '</span>' : '') + '</div></div>' +
    '<b style="font-size:15px;white-space:nowrap">' + money(g.gia) + 'đ</b></div>';
}
function bsiTheHd(r) {
  var c = gsTtHd(r.trang_thai);
  return '<div style="padding:8px 0;border-top:1px solid #eef0f3">' +
    '<div style="display:flex;align-items:center;gap:8px"><b style="flex:1;min-width:0;font-size:14.5px">' + h(r.ten_mon || r.mon) + '</b>' + gsChip(c) + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px">' + money(r.gia) + 'đ' + (r.gia_san ? ' · mức sàn ' + money(r.gia_san) + 'đ' : '') + (r.so_hd ? ' · ' + h(r.so_hd) : '') + ' · gửi ' + h(bsiDdMm(r.luc_gui)) + '</div>' +
    (r.ly_do ? '<div style="font-size:13px;color:#b42318;margin-top:2px">' + h(r.ly_do) + '</div>' : '') + '</div>';
}
/* Ô tìm món đặt trên đầu một danh sách của màn Giá khách sỉ, lọc ngay trên máy. */
function bsiOTim(id, idRong) {
  return '<input class="tin" id="' + id + '" type="search" placeholder="🔎 Tìm tên món, mã món" style="width:100%;margin:4px 0 6px;height:44px">' +
    '<div id="' + idRong + '" hidden style="font-size:13px;color:#667085;padding:6px 0 10px">Không có món nào khớp ô tìm.</div>';
}
function bsiGanTim(than, id, idRong, ds, thuocTinh) {
  var o = document.getElementById(id);
  if (!o) return;
  o.addEventListener('input', function () {
    var con = 0;
    ds.forEach(function (g) {
      var d = than.querySelector('[' + thuocTinh + '="' + g.ma + '"]');
      if (!d) return;
      /* Dòng có style display:flex riêng nên thuộc tính hidden không đủ ẩn: đặt cả display. */
      if (vgbKhop([g.ten, g.ma], o.value)) { d.removeAttribute('hidden'); d.style.display = 'flex'; con++; } else { d.setAttribute('hidden', ''); d.style.display = 'none'; }
    });
    var rong = document.getElementById(idRong);
    if (con) rong.setAttribute('hidden', ''); else rong.removeAttribute('hidden');
  });
}

async function scrGiaSi() {
  var tieuDe = 'Giá khách sỉ';
  if (!coQuyenBsiSales() || !bsiKhMo) { go(scrKhachSiWeb, true); return; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc giá của quán...</div></div>');
  var kq;
  try { kq = await api('vagabond.banh_si.bang_gia', { khach: bsiKhMo }); }
  catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Bấm quay lại rồi mở lại khách.</div></div>'); return; }
  var k = kq.khach || {}, gia = kq.gia || [], goiY = kq.goi_y || [], dsBang = kq.ds_bang || [], hd = kq.hd || [], ngung = kq.ngung || [];
  bsiSanMon = kq.san_mon || {};
  var html = '<div class="card" data-bsigiakh="' + h(k.name) + '" style="padding:12px 13px">' +
    '<div style="display:flex;align-items:center;gap:10px">' + bsiLogo(k.logo) +
    '<div style="font-size:17px;font-weight:800;flex:1;min-width:0">' + h(k.customer_name || k.name) + '</div></div>' +
    '<div style="font-size:13px;color:#667085;margin-bottom:4px">' + (k.tax_id ? 'MST ' + h(k.tax_id) : 'Chưa có mã số thuế') + '</div>' +
    bsiCongTac('web', 'Đặt sỉ trên web', 'Khách đăng nhập trang Bánh sỉ bằng mã Zalo hoặc WhatsApp', !!k.vgb_si_web) +
    bsiCongTac('ky', 'Trả cuối kỳ 15 ngày', 'Bật: hoá đơn ghi công nợ hạn 15 ngày. Tắt: chuyển khoản trước khi giao', !!k.vgb_si_cuoi_ky) +
    /* v1101 (anh Việt 27/12/2026): một quán nhiều người đặt, mỗi người một số Zalo kèm tên người phụ trách. */
    '<button data-bsisdt="1" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;padding:8px 0;background:none;border:none;text-align:left;cursor:pointer">' +
    '<span style="flex:1"><b style="font-size:14.5px">Người đặt hàng · ' + (k.nguoi || []).length + '</b><div style="font-size:13px;color:#667085">' +
    /* Tóm tắt tối đa hai dòng (luật màn: khối phụ không đẩy phần giá xuống); đủ danh sách ở sheet Người đặt hàng. */
    bsiTomNguoi(k.nguoi) +
    '</div></span><span>›</span></button>' +
    /* v1287: tên quán giữ tên quen, tên trên hoá đơn khai riêng ở đây. */
    '<button data-bsixhd="1" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;padding:8px 0;background:none;border:none;text-align:left;cursor:pointer">' +
    '<span style="flex:1"><b style="font-size:14.5px">Hoá đơn đứng tên</b><div style="font-size:13px;color:#667085">' + bsiDungTen(k.xhd) + '</div></span><span>›</span></button>' +
    /* v1101: giấy phép kinh doanh không bắt buộc; quán trả cuối kỳ chưa có thì nhắc màu vàng. */
    '<button data-bsigpkd="1" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;padding:8px 0;background:none;border:none;text-align:left;cursor:pointer">' +
    '<span style="flex:1"><b style="font-size:14.5px">Giấy phép kinh doanh</b><div style="font-size:13px;color:' + (!k.vgb_si_gpkd && k.vgb_si_cuoi_ky ? '#b45309' : '#667085') + '">' +
    (k.vgb_si_gpkd ? 'Đã có, bấm để xem hoặc thay' : k.vgb_si_cuoi_ky ? 'Chưa có. Quán trả cuối kỳ nên có bản chụp' : 'Chưa có, không bắt buộc') + '</div></span><span>›</span></button></div>';
  /* Bảng giá của quán: chip từng bảng đang bật. Bảng cho quán mới là mặc định (lưu trống). */
  var dangBac = kq.bac || '';
  html += '<div class="card" style="padding:10px 13px"><div style="font-size:13.5px;font-weight:700;margin-bottom:2px">Bảng giá của quán</div>' +
    '<div style="font-size:13px;color:#667085;margin-bottom:6px">Món chưa có giá hợp đồng thì quán trả giá bảng này. Bảng do giám đốc sửa ở màn Bảng giá sỉ.</div>' +
    (dsBang.length ? '<div class="chips" style="flex-wrap:wrap">' + dsBang.map(function (b) {
      var chon = b.cho_quan_moi ? !dangBac || dangBac === b.ten : dangBac === b.ten;
      return '<button class="chip' + (chon ? ' on' : '') + '" data-bsibac="' + h(b.cho_quan_moi ? '' : b.ten) + '" style="min-height:44px">' + h(dsNhanGon(b.ten)) + (b.cho_quan_moi ? ' (quán mới)' : '') + '</button>';
    }).join('') + '</div>' : '<div style="font-size:13px;color:#b45309">Chưa có bảng giá sỉ nào đang dùng. Giám đốc tạo ở màn Bảng giá sỉ.</div>') + '</div>';
  var hdMo = hd.filter(function (r) { return r.trang_thai === 'Chờ Kế toán duyệt' || r.trang_thai === 'Trả lại'; });
  if (hdMo.length) {
    html += '<div class="card" style="padding:6px 13px"><div style="font-size:13.5px;font-weight:700;margin:6px 0 2px">Giá hợp đồng chưa áp · ' + hdMo.length + '</div>' +
      hdMo.map(bsiTheHd).join('') + '</div>';
  }
  var soHd = gia.filter(function (g) { return g.nguon === 'hop_dong'; }).length;
  html += '<div class="card" style="padding:6px 13px"><div style="font-size:13.5px;font-weight:700;margin:6px 0 2px">Giá quán đang trả · ' + gia.length + ' món' + (soHd ? ', ' + soHd + ' giá hợp đồng' : '') + '</div>' +
    /* Codex PR 851: ô tìm món, lọc ngay trên máy (danh sách đã đủ món của quán). */
    (gia.length ? bsiOTim('bsiGiaTim', 'bsiGiaRong') : '') +
    (gia.length ? gia.map(function (g) { return bsiDongGia(g, kq); }).join('') :
      '<div style="font-size:13px;color:#b45309;padding:6px 0 10px">Chưa có món nào có giá: bảng của quán còn trống. Giám đốc điền giá ở màn Bảng giá sỉ, hoặc thêm giá hợp đồng bên dưới.</div>') + '</div>';
  /* v899: món Sales đã Ngừng bán cho quán (kể cả chuyển từ nút Thôi bán cũ), có nút Bán lại. */
  if (ngung.length) {
    html += '<div class="card" style="padding:6px 13px"><div style="font-size:13.5px;font-weight:700;margin:6px 0 2px">Món đã ngừng bán · ' + ngung.length + '</div>' +
      '<div style="font-size:13px;color:#667085">Quán không thấy các món này trên trang Bánh sỉ.</div>' + bsiOTim('bsiNgungTim', 'bsiNgungRong') +
      ngung.map(function (r) {
        return '<div data-bsingungmon="' + h(r.ma) + '" style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #eef0f3;min-height:44px">' + anhMon(r.anh) +
          '<div style="flex:1;min-width:0"><div style="font-weight:700;font-size:14.5px">' + h(r.ten) + '</div><div style="font-size:13px;color:#667085">' +
          gsChip({ chu: 'Ngừng bán', mau: '#475467', nen: '#f2f4f7' }) + ' từ ' + h(bsiDdMm(r.luc)) + (r.ly_do ? ' · ' + h(r.ly_do) : '') + '</div></div>' +
          '<button class="btn gh" data-bsibanlai="' + h(r.ma) + '" style="margin:0;width:auto;min-height:44px;padding:0 14px">Bán lại</button></div>';
      }).join('') + '</div>';
  }
  if (goiY.length) {
    html += '<div class="card" style="padding:6px 13px"><div style="font-size:13.5px;font-weight:700;margin:6px 0 2px">Gợi ý từ hoá đơn 180 ngày · ' + goiY.length + ' món</div>' + bsiOTim('bsiGoiYTim', 'bsiGoiYRong') +
      goiY.map(function (g) {
        return '<div data-bsigoiy="' + h(g.ma) + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #eef0f3;min-height:44px;cursor:pointer">' + anhMon(g.anh) +
          '<div style="flex:1;min-width:0"><div style="font-weight:700;font-size:14.5px">' + h(g.ten) + '</div><div style="font-size:13px;color:#667085">Đã trả ' + h(bsiDdMm(g.ngay)) + (g.tu_ma ? ' · mã sỉ ' + h(g.tu_ma) : '') + '</div></div>' +
          '<span style="font-size:14px;color:#0369a1;font-weight:700">' + money(g.gia) + 'đ ›</span></div>';
      }).join('') + '</div>';
  }
  var than = frame(tieuDe, html, { footer: '<button class="btn" id="bsiThemMon" style="margin:0">+ Thêm giá hợp đồng</button>' });
  document.getElementById('bsiThemMon').onclick = function () { bsiSheetThemMon(k.name); };
  /* Ô tìm cho từng danh sách món (Codex PR 851, PR 863): giá đang trả, món đã ngừng bán, gợi ý. */
  bsiGanTim(than, 'bsiGiaTim', 'bsiGiaRong', gia, 'data-bsigiamon');
  bsiGanTim(than, 'bsiNgungTim', 'bsiNgungRong', ngung, 'data-bsingungmon');
  bsiGanTim(than, 'bsiGoiYTim', 'bsiGoiYRong', goiY, 'data-bsigoiy');
  than.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-bsict]');
    if (t) {
      var la = t.getAttribute('data-bsict') === 'web';
      var moi = la ? !k.vgb_si_web : !k.vgb_si_cuoi_ky;
      if (!la && moi && !(await confirmSheet('Bật trả cuối kỳ 15 ngày?', 'Đơn của ' + (k.customer_name || k.name) + ' giao không cần chuyển khoản trước; hoá đơn ghi công nợ, hạn 15 ngày.' +
        (k.vgb_si_gpkd ? '' : ' Quán chưa có giấy phép kinh doanh: nên tải ở dòng Giấy phép kinh doanh.'), 'Bật công nợ'))) return;
      await bsiGoi('vagabond.banh_si.luu_khach', la ? { khach: k.name, dat_web: moi ? 1 : 0 } : { khach: k.name, cuoi_ky: moi ? 1 : 0 }, 'Đã lưu', scrGiaSi);
      return;
    }
    t = e.target.closest('[data-bsibac]');
    if (t) {
      var bang = t.getAttribute('data-bsibac');
      if (bang === dangBac || (!bang && !dangBac)) return;
      await bsiGoi('vagabond.gia_si.gan_bac', { khach: k.name, bang: bang }, 'Đã đổi bảng giá của quán thành ' + (bang || 'bảng quán mới'), scrGiaSi);
      return;
    }
    if (e.target.closest('[data-bsixhd]')) { bsiSheetXhd(k, function () { go(scrGiaSi, true); }); return; }
    if (e.target.closest('[data-bsigpkd]')) { bsiSheetGpkd(k); return; }
    if (e.target.closest('[data-bsisdt]')) { bsiSheetNguoiDat(k, k.nguoi || []); return; }
    t = e.target.closest('[data-bsigiamon]');
    if (t) {
      var g = gia.filter(function (x) { return x.ma === t.getAttribute('data-bsigiamon'); })[0];
      if (g) {
        var laHd = g.nguon === 'hop_dong';
        bsiSheetGia(k.name, Object.assign(laHd ? Object.assign({}, g) : { ma: g.ma, ten: g.ten, anh: g.anh, dvt: g.dvt, gia_bang: g.gia }, { dang_ban: 1 }), laHd ? g.gia : '', laHd, bsiSanMon[g.ma] || 0);
      }
      return;
    }
    t = e.target.closest('[data-bsibanlai]');
    if (t) {
      var nr = ngung.filter(function (x) { return x.ma === t.getAttribute('data-bsibanlai'); })[0];
      if (!nr || !(await confirmSheet('Bán lại ' + nr.ten + ' cho quán?', 'Món hiện lại trên trang Bánh sỉ của quán với giá hợp đồng còn hạn, không thì giá bảng của quán.', 'Bán lại'))) return;
      t.disabled = true;
      if (!(await bsiGoi('vagabond.banh_si.ban_lai', { khach: k.name, ma: nr.ma }, 'Đã bán lại ' + nr.ten + ' cho quán', scrGiaSi))) t.disabled = false;
      return;
    }
    t = e.target.closest('[data-bsigoiy]');
    if (t) { var y = goiY.filter(function (x) { return x.ma === t.getAttribute('data-bsigoiy'); })[0]; if (y) bsiSheetGia(k.name, { ma: y.ma, ten: y.ten, anh: y.anh, dvt: y.dvt, goi_y: y }, y.gia, false, bsiSanMon[y.ma] || 0); }
  });
}

/* ---------------- Giá sỉ ba tầng (v890, anh Việt duyệt ảnh 17/12/2026)

   Bánh sỉ chung mã với bánh lẻ, chỉ khác giá. Quán trả giá tầng cao nhất mình có:
   giá hợp đồng của quán > bảng giá quán được gán (Sỉ thường, Sỉ lớn...) > bảng giá
   cho quán mới (Sỉ chung, ba mức số lượng). Máy chủ: vagabond/gia_si.py, giá quán
   trả luôn đọc qua banh_si.gia_cua_khach.

   Ba màn ở đây:
   - Bảng giá sỉ: các bảng có TÊN, quản lý như Bảng giá theo điểm bán. Chỉ giám đốc
     sửa (máy chủ chặn cả Desk); Sales, Kế toán xem.
   - Giá hợp đồng chờ duyệt: Kế toán duyệt hoặc trả lại giá hợp đồng thấp hơn bảng
     mức sàn (anh Việt: Kế toán duyệt, giám đốc không duyệt).
   - Màn Giá khách sỉ (scrGiaSi ở trên) dùng gsChip, gsNguon ở đây.
   Viết chung tệp 64-banh-si.js vì 100 số thứ tự phần đã dùng hết. */

var QUYEN_GS_XEM = ['Giám đốc', 'AP Giám đốc', 'System Manager', 'Accounts Manager', 'Accounts User', 'AP Kiểm soát (FIN)', 'Sales User', 'Sales Manager'];
var QUYEN_GS_DUYET = ['Accounts Manager', 'Accounts User', 'AP Kiểm soát (FIN)', 'System Manager'];
function coQuyenGiaSiXem() { return QUYEN_GS_XEM.some(function (v) { return hasRole(v); }); }
function coQuyenGiaSiDuyet() { return QUYEN_GS_DUYET.some(function (v) { return hasRole(v); }); }

var GS_KIEU = [
  { k: 'Một giá mỗi món', ten: 'Một giá mỗi món', giai: 'Mỗi món một giá, đặt bao nhiêu cũng vậy. Hợp cho bảng của quán đã thương lượng.' },
  { k: 'Ba mức số lượng', ten: 'Ba mức số lượng', giai: 'Đặt càng nhiều cái một món trong một đơn thì giá càng thấp. Hợp cho bảng quán mới.' }
];

/* Nguồn giá của một món với một quán: chữ và màu chip. PHÉP THUẦN. */
function gsNguon(nguon, tenBang) {
  if (nguon === 'hop_dong') return { chu: 'Hợp đồng', nen: '#dcfce7', mau: '#166534' };
  if (nguon === 'bac') return { chu: dsNhanGon(tenBang || 'Bảng của quán'), nen: '#e0f2fe', mau: '#075985' };
  return { chu: dsNhanGon(tenBang || 'Bảng quán mới'), nen: '#f2f4f7', mau: '#475467' };
}
function gsChip(c) {
  return '<span style="display:inline-block;background:' + c.nen + ';color:' + c.mau + ';border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700;white-space:nowrap">' + h(c.chu) + '</span>';
}
/* Trạng thái giá hợp đồng: chữ và màu (xanh xong, vàng chờ, đỏ cần xử, xám huỷ). PHÉP THUẦN. */
function gsTtHd(tt) {
  if (tt === 'Đã duyệt') return { chu: 'Đã duyệt', nen: '#dcfce7', mau: '#166534' };
  if (tt === 'Trả lại') return { chu: 'Bị trả lại', nen: '#fee4e2', mau: '#b42318' };
  if (tt === 'Đã huỷ') return { chu: 'Đã huỷ', nen: '#f2f4f7', mau: '#667085' };
  return { chu: 'Chờ Kế toán duyệt', nen: '#fef3c7', mau: '#92400e' };
}
/* Tiêu đề ba cột giá của bảng ba mức. PHÉP THUẦN. */
function gsCot(b) {
  if (!b || b.kieu !== 'Ba mức số lượng') return ['Giá'];
  var m2 = +b.muc_2 || 50, m3 = +b.muc_3 || 200;
  return ['Dưới ' + m2, m2 + ' - ' + (m3 - 1), 'Từ ' + m3];
}
/* Một dòng mô tả bảng: dùng cho ai, kiểu giá, số món, số quán. PHÉP THUẦN. */
function gsMoTa(b) {
  var ra = [];
  if (b.cho_quan_moi) ra.push('Gửi tự động cho quán mới xin giá');
  if (b.la_muc_san) ra.push('Mức sàn: giá hợp đồng thấp hơn bảng này chờ Kế toán duyệt');
  if (!b.cho_quan_moi && !b.la_muc_san) ra.push('Cho quán Sales gán');
  if (b.tat) ra.push('Đang ngừng dùng');
  return ra.join(' · ');
}

/* ================================================= Bảng giá sỉ */

var GS = { ten: '', ds: null, kq: null, chip: 'tat_ca', tim: '', sua: {} };

/* Giá đang hiện ở ô (đã sửa chưa lưu, hoặc đang lưu). o: 'g1' | 'g2' | 'g3'. */
function gsGiaO(m, o) {
  var s = GS.sua[m.ma];
  if (s && Object.prototype.hasOwnProperty.call(s, o)) return s[o];
  return m[o] ? String(m[o]) : '';
}
/* Các món đã đổi so với giá đang lưu, dạng máy chủ nhận. PHÉP THUẦN trên GS. */
function gsDsDoi() {
  var ra = [], ba = GS.kq && GS.kq.bang && GS.kq.bang.kieu === 'Ba mức số lượng';
  ((GS.kq && GS.kq.mon) || []).forEach(function (m) {
    if (!GS.sua[m.ma]) return;
    var g = ['g1', 'g2', 'g3'].map(function (o) { return +String(gsGiaO(m, o)).replace(/[^0-9]/g, '') || 0; });
    if (!ba) { g[1] = 0; g[2] = 0; }
    var cu = [+m.g1 || 0, ba ? (+m.g2 || 0) : 0, ba ? (+m.g3 || 0) : 0];
    if (g.join() === cu.join()) return;
    if (!g[0]) { if (cu[0]) ra.push({ ma: m.ma, ten: m.ten, bo: 1 }); return; }
    ra.push({ ma: m.ma, ten: m.ten, g1: g[0], g2: g[1] || null, g3: g[2] || null });
  });
  return ra;
}
function gsLoc(mon, chip, tim) {
  return (mon || []).filter(function (m) {
    if (!locQua(chip, function (k) { return k === 'co_gia' ? +m.g1 > 0 : k === 'chua_gia' ? !(+m.g1 > 0) : k.indexOf('nhom:') === 0 ? m.nhom === k.slice(5) : true; })) return false;
    if (tim && !vgbKhop([m.ten, m.ma, m.nhom], tim)) return false;
    return true;
  });
}

async function scrBangGiaSi(ten) {
  if (qvChan('BGSI', 'Bảng giá sỉ')) return;
  var tieuDe = 'Bảng giá sỉ';
  if (!qvCo('BGSI', coQuyenGiaSiXem())) { frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho giám đốc, Sales và Kế toán.</div></div>'); return; }
  if (ten && ten !== GS.ten) { GS.ten = ten; GS.sua = {}; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc bảng giá sỉ...</div></div>');
  var conMan = vgbManNay(scrBangGiaSi);
  try {
    GS.ds = await api('vagabond.gia_si.ds_bang', {});
    var rows = (GS.ds && GS.ds.rows) || [];
    if (!GS.ten || !rows.some(function (r) { return r.name === GS.ten; })) { GS.ten = rows.length ? rows[0].name : ''; GS.sua = {}; }
    GS.kq = GS.ten ? await api('vagabond.gia_si.xem_bang', { ten: GS.ten }) : null;
  } catch (e) {
    if (!conMan()) return;
    if (qvLoi(e, tieuDe)) return;
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Kiểm tra mạng rồi mở lại màn.</div></div>');
    return;
  }
  if (!conMan()) return;
  gsVe();
}

function gsVe() {
  var ds = (GS.ds && GS.ds.rows) || [], sua = !!(GS.ds && GS.ds.sua);
  if (!GS.kq) {
    var rong = frame('Bảng giá sỉ', (typeof vgbCapMan === 'function' ? vgbCapMan('BGSI') : '') + '<div class="emp"><div class="e1">📋</div><div>Chưa có bảng giá sỉ nào.' +
      (sua ? ' Bấm Bảng giá mới để tạo bảng đầu tiên.' : ' Giám đốc tạo bảng ở màn này.') + '</div></div>',
      sua ? { footer: '<button class="btn" data-gsmoi="1" style="margin:0">+ Bảng giá mới</button>' } : null);
    var bm = document.querySelectorAll('[data-gsmoi]')[0];
    if (bm) bm.onclick = gsSheetMoi;
    return rong;
  }
  var b = GS.kq.bang || {}, mon = GS.kq.mon || [], ba = b.kieu === 'Ba mức số lượng', cot = gsCot(b);
  var co = mon.filter(function (m) { return +m.g1 > 0; });
  var nhom = {};
  mon.forEach(function (m) { if (m.nhom) nhom[m.nhom] = (nhom[m.nhom] || 0) + 1; });
  /* Hàng 1: tên bảng (đếm số món có giá), Bảng giá mới. */
  var html = '<div class="card" style="padding:10px 12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([{ ten: 'Bảng giá', phai: 1, html: kmHangChip(ds.map(function (r) {
      return posChipNut('data-gsbang="' + h(r.name) + '"', h(dsNhanGon(r.name)) + ' · ' + money(r.so_mon || 0) + (r.tat ? ' · ngừng' : ''), r.name === GS.ten, false, '#0d9488');
    }).join('')) }], { nut: sua ? posChipNut('data-gsmoi="1"', '+ Bảng giá mới', false, false, '#4338ca') : '' }) +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5"><b style="color:#101828">' + h(b.ten) + '</b> · ' + h(b.kieu) +
    (b.ap_tu ? ' · áp dụng từ ' + h(bsiDdMm(b.ap_tu)) : '') + ' · ' + money(b.so_quan || 0) + ' quán đang gán<br>' + h(gsMoTa(b)) + '</div>' +
    (sua ? '<div style="display:flex;flex-direction:row;gap:8px">' +
      '<button class="btn gh" data-gsxuat="1" style="margin:0;flex:1">Tải Excel</button>' +
      '<button class="btn gh" data-gsnap="1" style="margin:0;flex:1">Nạp Excel</button>' +
      '<button class="btn gh" data-gsdung="1" style="margin:0;flex:1">Cách dùng</button></div>' : '') + '</div>';
  /* Hàng 2: có giá / chưa có giá / nhóm món / tất cả; ô tìm. Bảng giá là bảng tra, không có
     khoảng ngày nên bỏ hàng chip ngày (như Bảng giá theo điểm bán). */
  var chip = function (k, chu, so) { return posChipNut('data-gschip="' + h(k) + '"', chu + ' · ' + money(so), GS.chip === k, false, '#4338ca'); };
  html += '<div class="card" style="padding:10px 12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([{ ten: 'Nhóm món', tap: GS.chip === 'tat_ca' ? '' : GS.chip, html: kmHangChip(chip('co_gia', 'Có giá', co.length) + chip('chua_gia', 'Chưa có giá', mon.length - co.length) +
      Object.keys(nhom).sort().map(function (n) { return chip('nhom:' + n, h(dsNhanGon(n)), nhom[n]); }).join('') +
      chip('tat_ca', 'Tất cả món bán', mon.length)) }]) +
    '<input class="tin" id="gsTim" type="search" placeholder="🔎 Tìm tên món, nhóm" value="' + h(GS.tim) + '" style="width:100%;margin:0;height:44px"></div>';
  var loc = gsLoc(mon, GS.chip, GS.tim);
  var o = function (m, k) {
    var gt = gsGiaO(m, k), cu = m[k] ? String(m[k]) : '';
    var doi = GS.sua[m.ma] && Object.prototype.hasOwnProperty.call(GS.sua[m.ma], k) && (+String(gt).replace(/[^0-9]/g, '') || 0) !== (+cu || 0);
    return '<input data-gsgia="' + h(m.ma) + '|' + k + '" data-oso="tien" inputmode="numeric" placeholder="trống" aria-label="' + h(m.ten) + ' ' + h(cot[k === 'g1' ? 0 : k === 'g2' ? 1 : 2]) + '"' +
      ' value="' + h(gt ? money(+String(gt).replace(/[^0-9]/g, '') || 0) : '') + '"' + (sua ? '' : ' disabled') +
      ' style="flex:1 1 0;min-width:0;height:44px;box-sizing:border-box;text-align:right;padding:0 8px;border-radius:9px;font-size:14px;font-family:inherit;border:1.5px solid ' +
      (doi ? '#0d9488;background:#f0fdfa' : '#e4e7ec;background:#fff') + '">';
  };
  html += '<div class="card" style="padding:4px 12px">' +
    '<div style="display:flex;flex-direction:row;gap:6px;font-size:13px;color:#667085;padding:8px 0 4px"><span style="flex:1">Món · giá mỗi cái, đã gồm VAT</span></div>' +
    (loc.length ? loc.map(function (m) {
      return '<div data-gsmon="' + h(m.ma) + '" style="padding:8px 0;border-top:1px solid #f2f4f7">' +
        '<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + anhMon(m.anh) +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;color:#101828;overflow-wrap:anywhere">' + h(m.ten) + '</div>' +
        '<div style="font-size:13px;color:#667085">' + h(m.nhom || '') + (m.chung && GS.kq.bang.ten !== GS.kq.bang.bang_moi ? ' · bảng quán mới từ ' + money(m.chung) : '') + '</div></div>' +
        (ba ? '' : '<div style="flex:0 0 104px;display:flex">' + o(m, 'g1') + '</div>') + '</div>' +
        (ba ? '<div style="display:flex;flex-direction:row;gap:6px;margin-top:6px">' +
          ['g1', 'g2', 'g3'].map(function (k, i) {
            return '<label style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:2px;font-size:13px;color:#667085">' + h(cot[i]) + o(m, k) + '</label>';
          }).join('') + '</div>' : '') + '</div>';
    }).join('') : '<div style="padding:18px 0;color:#667085;text-align:center">Không có món nào khớp. Bấm Tất cả món bán để thêm giá cho món khác.</div>') + '</div>';
  if (!sua) html += '<div style="font-size:13px;color:#92400e;margin:4px 16px 0;line-height:1.5">Bạn xem được bảng giá, chỉ giám đốc sửa được. Sales gửi giá hợp đồng riêng cho quán ở màn Khách sỉ web.</div>';
  var ls = GS.kq.lich_su || [];
  if (ls.length) {
    html += '<div class="card" style="padding:8px 12px"><div style="font-size:13.5px;font-weight:700;margin:2px 0 4px">Lần đổi giá gần nhất</div>' +
      ls.slice(0, 6).map(function (x) {
        var tenMon = (mon.filter(function (m) { return m.ma === x.mon; })[0] || {}).ten || '';
        return '<div style="font-size:13px;color:#475467;padding:4px 0;border-top:1px solid #f2f4f7">' + h(x.luc) + ' · ' + h(x.ai) +
          (tenMon ? ' · ' + h(tenMon) : '') + ': ' + (x.cu != null ? money(x.cu) : 'trống') + ' thành ' + (x.moi != null ? money(x.moi) : 'trống') + '</div>';
      }).join('') + '</div>';
  }
  html += '<div style="font-size:13px;color:#667085;margin:10px 16px 18px;line-height:1.5">Ô trống là món không có trong bảng: quán dùng bảng này không thấy món đó, trừ khi có giá hợp đồng. Đơn đã đặt giữ giá cũ.</div>';
  var soDoi = gsDsDoi().length;
  var than = frame('Bảng giá sỉ', (typeof vgbCapMan === 'function' ? vgbCapMan('BGSI') : '') + html, sua ? { footer: '<button class="btn" data-gsluu="1" style="margin:0"' + (soDoi ? '' : ' disabled') + '>' +
    (soDoi ? 'Lưu ' + soDoi + ' giá đã đổi' : 'Chưa đổi giá nào') + '</button>' } : null);
  var tim = document.getElementById('gsTim');
  if (tim) tim.oninput = function () {
    GS.tim = tim.value; clearTimeout(GS.tre);
    GS.tre = setTimeout(gsVe, 350);
  };
  /* Gõ giá thì cập nhật tại chỗ, không vẽ lại màn (giữ con trỏ). */
  than.addEventListener('input', function (e) {
    var t = e.target.closest('[data-gsgia]');
    if (!t) return;
    var p = t.getAttribute('data-gsgia').split('|');
    GS.sua[p[0]] = GS.sua[p[0]] || {};
    GS.sua[p[0]][p[1]] = String(t.value || '').replace(/[^0-9]/g, '');
    var m = mon.filter(function (x) { return x.ma === p[0]; })[0] || {};
    var doi = (+GS.sua[p[0]][p[1]] || 0) !== (+m[p[1]] || 0);
    t.style.borderColor = doi ? '#0d9488' : '#e4e7ec';
    t.style.background = doi ? '#f0fdfa' : '#fff';
    var n = gsDsDoi().length, nl = document.querySelectorAll('[data-gsluu]')[0];
    if (nl) { nl.disabled = !n; nl.textContent = n ? 'Lưu ' + n + ' giá đã đổi' : 'Chưa đổi giá nào'; }
  });
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-gschip]');
    if (t) { GS.chip = t.getAttribute('data-gschip'); return gsVe(); }
    t = e.target.closest('[data-gsbang]');
    if (t) {
      if (gsDsDoi().length) return toast('Lưu hoặc bỏ các giá đã đổi trước khi sang bảng khác.', 3600);
      var tb = t.getAttribute('data-gsbang');
      return go(function () { return scrBangGiaSi(tb); }, true);
    }
    if (e.target.closest('[data-gsmoi]')) return gsSheetMoi();
    if (e.target.closest('[data-gsxuat]')) return gsXuat();
    if (e.target.closest('[data-gsnap]')) return gsNap();
    if (e.target.closest('[data-gsdung]')) return gsSheetDung(b);
  });
  var bl = document.querySelectorAll('[data-gsluu]')[0];
  if (bl) bl.onclick = gsLuu;
  return than;
}

async function gsLuu() {
  var ds = gsDsDoi();
  if (!ds.length) return;
  busy(true);
  try {
    var kq = await api('vagabond.gia_si.luu_bang', { ten: GS.ten, thay_doi: JSON.stringify(ds), modified: (GS.kq.bang || {}).modified || '' });
    busy(false);
    GS.sua = {};
    toast('Đã lưu ' + ((kq && kq.doi) || ds.length) + ' giá của ' + GS.ten + '. Đơn mới dùng giá này, đơn đã đặt giữ giá cũ.', 4200);
    go(function () { return scrBangGiaSi(GS.ten); }, true);
  } catch (e) { busy(false); baoTin(errMsg(e)); }
}

async function gsXuat() {
  busy(true);
  try {
    var f = await api('vagabond.gia_si.xuat_excel_bang', { ten: GS.ten });
    busy(false);
    bcTaiVe(f.ten_file, f.b64);
  } catch (e) { busy(false); baoTin(errMsg(e)); }
}

function gsNap() {
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = '.xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
  inp.style.display = 'none';
  inp.onchange = function () {
    var f = inp.files && inp.files[0];
    inp.remove();
    if (!f) return;
    var rd = new FileReader();
    rd.onload = async function () {
      busy(true);
      try {
        var kq = await api('vagabond.gia_si.nap_excel_bang', { ten: GS.ten, b64: String(rd.result || '').split(',').pop() });
        busy(false);
        gsApNap((kq && kq.thay_doi) || []);
      } catch (e) { busy(false); baoTin(errMsg(e)); }
    };
    rd.readAsDataURL(f);
  };
  document.body.appendChild(inp);
  inp.click();
}
/* Giá đọc từ Excel thành ô "đã đổi" để xem lại rồi mới bấm Lưu. Món không còn bán thì bỏ, báo số. */
function gsApNap(ds) {
  var co = {};
  ((GS.kq && GS.kq.mon) || []).forEach(function (m) { co[m.ma] = m; });
  var lay = 0, bo = 0;
  ds.forEach(function (x) {
    if (!co[x.ma]) { bo++; return; }
    GS.sua[x.ma] = { g1: String(x.g1 || ''), g2: String(x.g2 || ''), g3: String(x.g3 || '') };
    lay++;
  });
  GS.chip = 'tat_ca';
  gsVe();
  var doi = gsDsDoi().length;
  baoTin('Đã đọc ' + lay + ' dòng từ Excel, ' + doi + ' món khác giá đang lưu.' + (bo ? ' Bỏ ' + bo + ' dòng có món không còn bán.' : '') +
    (doi ? ' Xem lại rồi bấm Lưu ' + doi + ' giá đã đổi.' : ''));
}

/* Tạo bảng mới: tên, kiểu giá, dùng cho ai, chép giá từ bảng nào, áp dụng từ. */
function gsSheetMoi() {
  var ds = (GS.ds && GS.ds.rows) || [];
  var st = { kieu: 'Một giá mỗi món', moi: 0, chep: GS.ten || '' };
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 8px">Bảng giá mới</div><div id="gsMoiThan"></div>');
  function ve() {
    ov.querySelector('#gsMoiThan').innerHTML =
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:4px 0 6px">Tên bảng giá</div>' +
      '<input class="nt" id="gsMoiTen" maxlength="60" placeholder="Ví dụ Sỉ chung 2027" value="' + h(st.ten || '') + '" style="height:48px;padding:0 12px;width:100%;box-sizing:border-box;font-size:16px">' +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Kiểu giá</div>' +
      GS_KIEU.map(function (x) {
        return '<button data-gsmkieu="' + h(x.k) + '" aria-pressed="' + (st.kieu === x.k) + '" style="display:block;width:100%;text-align:left;min-height:48px;padding:9px 12px;margin-bottom:6px;border-radius:12px;cursor:pointer;background:' +
          (st.kieu === x.k ? '#f0fdfa;border:1.5px solid #0d9488' : '#fff;border:1.5px solid #e4e7ec') + '"><b style="font-size:14.5px">' + h(x.ten) + '</b><div style="font-size:13px;color:#667085">' + h(x.giai) + '</div></button>';
      }).join('') +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Dùng cho</div>' +
      [[0, 'Quán được Sales gán', 'Sales chọn bảng này cho từng quán ở màn Khách sỉ web.'], [1, 'Quán mới xin giá', 'Quán bấm Nhận bảng giá trên trang Bánh sỉ nhận bảng này qua Zalo. Chỉ một bảng.']].map(function (x) {
        return '<button data-gsmdung="' + x[0] + '" aria-pressed="' + (st.moi === x[0]) + '" style="display:block;width:100%;text-align:left;min-height:48px;padding:9px 12px;margin-bottom:6px;border-radius:12px;cursor:pointer;background:' +
          (st.moi === x[0] ? '#f0fdfa;border:1.5px solid #0d9488' : '#fff;border:1.5px solid #e4e7ec') + '"><b style="font-size:14.5px">' + h(x[1]) + '</b><div style="font-size:13px;color:#667085">' + h(x[2]) + '</div></button>';
      }).join('') +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Chép giá từ</div>' +
      kmHangChip(posChipNut('data-gsmchep=""', 'Không chép', !st.chep) + ds.map(function (r) {
        return posChipNut('data-gsmchep="' + h(r.name) + '"', h(dsNhanGon(r.name)), st.chep === r.name);
      }).join('')) +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Áp dụng từ</div>' +
      '<input class="nt" id="gsMoiTu" type="date" value="' + h(st.tu || '') + '" style="height:48px;padding:0 12px;width:100%;box-sizing:border-box;font-size:16px">' +
      '<div style="font-size:13px;color:#667085;margin-top:4px">Trống là áp ngay khi lưu giá.</div>' +
      '<button class="btn" data-gsmok="1" style="margin:14px 0 0">Tạo bảng giá</button>' +
      '<button class="btn gh" data-gsmdong="1" style="margin-top:9px">Để sau</button>';
  }
  function giu() {
    var a = ov.querySelector('#gsMoiTen'), b = ov.querySelector('#gsMoiTu');
    if (a) st.ten = a.value; if (b) st.tu = b.value;
  }
  ve();
  ov.addEventListener('click', async function (e) {
    var t;
    if (e.target.closest('[data-gsmdong]')) { ov.remove(); return; }
    if ((t = e.target.closest('[data-gsmkieu]'))) { giu(); st.kieu = t.getAttribute('data-gsmkieu'); return ve(); }
    if ((t = e.target.closest('[data-gsmdung]'))) { giu(); st.moi = +t.getAttribute('data-gsmdung'); return ve(); }
    if ((t = e.target.closest('[data-gsmchep]'))) { giu(); st.chep = t.getAttribute('data-gsmchep'); return ve(); }
    if (!(t = e.target.closest('[data-gsmok]'))) return;
    giu();
    if (String(st.ten || '').trim().length < 2) { toast('Đặt tên bảng giá, ví dụ Sỉ chung 2027.', 3200); return; }
    t.disabled = true;
    var kq = await bsiGoi('vagabond.gia_si.tao_bang', { ten: st.ten.trim(), kieu: st.kieu, cho_quan_moi: st.moi, chep_tu: st.chep || '', ap_tu: st.tu || '' },
      'Đã tạo bảng ' + st.ten.trim() + '. Gõ giá từng món rồi bấm Lưu.');
    if (!kq) { t.disabled = false; return; }
    ov.remove();
    GS.sua = {};
    go(function () { return scrBangGiaSi(kq.ten || st.ten.trim()); }, true);
  });
}

/* Cách dùng của bảng đang xem: gửi quán mới, mức sàn, ngừng dùng, áp dụng từ. */
function gsSheetDung(b) {
  var st = { moi: !!b.cho_quan_moi, san: !!b.la_muc_san, tat: !!b.tat };
  var ov = bsiMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 4px">Cách dùng ' + h(b.ten) + '</div><div id="gsDungThan"></div>');
  function ve() {
    ov.querySelector('#gsDungThan').innerHTML =
      bsiCongTac('moi', 'Gửi cho quán mới xin giá', 'Quán bấm Nhận bảng giá trên trang Bánh sỉ nhận bảng này ngay qua Zalo. Bật ở đây thì bảng đang gửi thôi gửi.', st.moi) +
      bsiCongTac('san', 'Mức sàn giá hợp đồng', 'Sales gửi giá hợp đồng thấp hơn bảng này thì Kế toán duyệt mới áp.', st.san) +
      bsiCongTac('tat', 'Ngừng dùng bảng này', 'Quán đang gán bảng này trả giá bảng quán mới. Không xoá giá.', st.tat) +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:10px 0 6px">Áp dụng từ</div>' +
      '<input class="nt" id="gsDungTu" type="date" value="' + h(b.ap_tu || '') + '" style="height:48px;padding:0 12px;width:100%;box-sizing:border-box;font-size:16px">' +
      '<button class="btn" data-gsdok="1" style="margin:14px 0 0">Lưu cách dùng</button>' +
      '<button class="btn gh" data-gsddong="1" style="margin-top:9px">Để sau</button>';
  }
  ve();
  ov.addEventListener('click', async function (e) {
    var t;
    if (e.target.closest('[data-gsddong]')) { ov.remove(); return; }
    if ((t = e.target.closest('[data-bsict]'))) {
      var k = t.getAttribute('data-bsict');
      var tu = ov.querySelector('#gsDungTu').value;
      st[k] = !st[k]; b.ap_tu = tu; return ve();
    }
    if (!(t = e.target.closest('[data-gsdok]'))) return;
    t.disabled = true;
    var ok = await bsiGoi('vagabond.gia_si.doi_bang', { ten: b.ten, cho_quan_moi: st.moi ? 1 : 0, la_muc_san: st.san ? 1 : 0, tat: st.tat ? 1 : 0,
      ap_tu: ov.querySelector('#gsDungTu').value || '' }, 'Đã lưu cách dùng ' + b.ten);
    if (!ok) { t.disabled = false; return; }
    ov.remove();
    go(function () { return scrBangGiaSi(b.ten); }, true);
  });
}

/* ================================================= Giá hợp đồng chờ duyệt */

var GHD = { tt: 'Chờ Kế toán duyệt', khach: '', ky: '', tim: '' };

/* v1257: đề xuất của hệ thống cho một giá chờ duyệt (gia_si.danh_gia). PHÉP THUẦN. */
var GHD_MAU = { duyet: { nen: '#dcfce7', mau: '#166534' }, xem: { nen: '#fef3c7', mau: '#92400e' }, tra: { nen: '#fee4e2', mau: '#b42318' }, thieu: { nen: '#f2f4f7', mau: '#475467' } };
function ghdPhanTram(x) { return String(x).replace('.', ',') + '%'; }
function ghdSo(nhan, so, phu) {
  return '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#475467">' + h(nhan) + '</div><div style="font-size:16px;font-weight:700">' + h(so) + '</div>' +
    (phu ? '<div style="font-size:13px;color:#475467">' + h(phu) + '</div>' : '') + '</div>';
}
/* Hai dòng tóm tắt đứng trên nút; phần dài ở ghdChiTiet, dưới nút, bấm mới mở (luật màn hình điều 17). */
function ghdDanhGia(d) {
  if (!d) return '';
  var m = GHD_MAU[d.muc] || GHD_MAU.thieu;
  return '<div style="display:flex;align-items:center;gap:8px"><span style="font-size:13px;color:#475467">Hệ thống đề xuất</span>' + gsChip({ chu: d.chu, nen: m.nen, mau: m.mau }) + '</div>' +
    '<div style="font-size:14px;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
    (d.gia_von != null ? 'Giá vốn <b>' + money(d.gia_von) + ' đ</b>, ' + ghdPhanTram(d.ty_le) + ' giá chưa thuế' : 'Chưa tính được giá vốn, xem lý do bên dưới') + '</div>';
}
function ghdChiTiet(d) {
  if (!d) return '';
  var ra = '<details style="font-size:13px;margin-top:4px"><summary style="min-height:44px;line-height:44px;cursor:pointer;color:#475467">Xem chi tiết so giá</summary>' +
    '<div style="font-size:14px;line-height:1.45">' + h(d.ly_do) + '</div>';
  if (d.gia_von != null) ra += '<div style="display:flex;gap:10px;margin-top:8px">' + ghdSo('Giá vốn', money(d.gia_von) + ' đ', ghdPhanTram(d.ty_le) + ' giá chưa thuế') +
    ghdSo('Còn lại', money(d.lai) + ' đ', 'sau thuế ' + ghdPhanTram(d.thue)) + (+d.gia_le > 0 ? ghdSo('Giá bán lẻ', money(d.gia_le) + ' đ', d.giam_le > 0 ? 'sỉ giảm ' + ghdPhanTram(d.giam_le) : '') : '') + '</div>';
  else if (+d.gia_le > 0) ra += '<div style="font-size:13px;color:#475467;margin-top:4px">Giá bán lẻ ' + money(d.gia_le) + ' đ</div>';
  var k = d.quan_khac || [];
  if (k.length) ra += '<div style="font-size:13px;color:#475467;margin-top:6px">' + d.so_quan + ' quán khác đang trả ' + money(k[0]) + (k[1] !== k[0] ? ' tới ' + money(k[1]) : '') + ' đ</div>';
  return ra + '</details>';
}
/* Tải đề xuất SAU khi màn đã vẽ: đọc mọi công thức mất vài giây, Kế toán vẫn duyệt được ngay. */
async function ghdTaiDanhGia(than, conMan, giu) {
  var o = than.querySelectorAll('[data-ghddg]');
  if (!o.length) return;
  function dien(ham) { for (var i = 0; i < o.length; i++) o[i].innerHTML = ham(o[i].getAttribute('data-ghddg')); }
  var ct = than.querySelectorAll('[data-ghdct]');
  try {
    var kq = await api('vagabond.gia_si.danh_gia_cho', {});
    if (!conMan()) return;
    giu.dong = kq.dong || {};
    dien(function (ten) { return ghdDanhGia(giu.dong[ten]) || '<span style="font-size:13px;color:#475467">Giá này vừa được xử, tải lại màn.</span>'; });
    for (var j = 0; j < ct.length; j++) ct[j].innerHTML = ghdChiTiet(giu.dong[ct[j].getAttribute('data-ghdct')]);
  } catch (e) {
    if (conMan()) dien(function () { return '<span style="font-size:13px;color:#92400e">Chưa so được giá vốn: ' + h(errMsg(e)) + ' Duyệt và trả lại vẫn dùng được.</span>'; });
  }
}

async function scrGiaHdCho() {
  var tieuDe = 'Giá hợp đồng sỉ';
  if (qvChan('GHDSI')) return;
  if (!qvCo('GHDSI', coQuyenGiaSiXem())) { frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Kế toán, Sales và giám đốc.</div></div>'); return; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc giá hợp đồng...</div></div>');
  var conMan = vgbManNay(scrGiaHdCho);
  var kq;
  try { kq = await api('vagabond.gia_si.ds_hd', { trang_thai: GHD.tt, khach: GHD.khach, ky: GHD.ky, tim: GHD.tim }); }
  catch (e) { if (!conMan()) return; if (qvLoi(e, "GHDSI")) return; frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Kiểm tra mạng rồi mở lại màn.</div></div>'); return; }
  if (!conMan()) return;
  var rows = kq.rows || [], dem = kq.dem_tt || {};
  dem.tat_ca = kq.tong || 0;
  var demKh = kq.dem_kh || {};
  var cc = { ma: 'ghd', ho: [
    { k: 'tt', nhieu: 1, chon: GHD.tt, mau: '#4338ca', dem: dem, tatCa: 'Tất cả', ds: (kq.trang_thai || []).map(function (t) { return { k: t, ten: gsTtHd(t).chu }; }) },
    { k: 'kh', nhieu: 1, chon: GHD.khach, mau: '#0d9488', dem: Object.assign({ tat_ca: rows.length }, demKh), tatCa: 'Mọi quán',
      ds: Object.keys(demKh).sort().map(function (t) { return { k: t, ten: dsNhanGon(t) }; }) },
    { k: 'ky', chon: GHD.ky, mau: '#b45309', tatCa: 'Mọi ngày', ds: [{ k: 'thang_nay', ten: 'Tháng này' }, { k: 'thang_truoc', ten: 'Tháng trước' }] }],
    tim: { gt: GHD.tim, goiY: '🔎 Tìm tên món, quán, số hợp đồng' } };
  var duyet = !!kq.duyet;
  /* Giá vốn chỉ cho Kế toán và giám đốc (máy chủ cũng chặn); Sales không thấy khối này. */
  var xemVon = duyet || ['Giám đốc', 'AP Giám đốc', 'System Manager'].some(function (v) { return hasRole(v); });
  var giu = { dong: {} };
  var html = dsCongCu(cc);
  html += rows.length ? rows.map(function (r) {
    var c = gsTtHd(r.trang_thai), thap = +r.gia_san > 0 && +r.gia < +r.gia_san;
    return '<div class="card" data-ghd="' + h(r.name) + '" style="padding:12px 13px">' +
      '<div style="display:flex;align-items:center;gap:10px">' + anhMon(r.anh) +
      '<div style="flex:1;min-width:0"><b style="font-size:15px">' + h(r.ten_mon || r.mon) + '</b><div style="font-size:13px;color:#475467">' + h(r.ten_khach || r.khach) + '</div></div>' +
      gsChip(c) + '</div>' +
      '<div style="font-size:14px;margin-top:6px">Giá hợp đồng <b>' + money(r.gia) + ' đ</b>' +
      (+r.gia_san > 0 ? ' · mức sàn ' + money(r.gia_san) + ' đ' + (thap ? ' <span style="color:#b42318;font-weight:700">(thấp hơn ' + money(r.gia_san - r.gia) + ' đ)</span>' : '')
        : ' · <span style="color:#b45309">món chưa có trong bảng mức sàn</span>') + '</div>' +
      '<div style="font-size:13px;color:#475467;margin-top:2px">' + (r.so_hd ? 'Hợp đồng ' + h(r.so_hd) + ' · ' : '') + 'từ ' + h(bsiDdMm(r.tu_ngay)) +
      (r.den_ngay ? ' tới ' + h(bsiDdMm(r.den_ngay)) : ', không hạn') + ' · ' + h(r.ten_nguoi_gui || 'Sales') + ' gửi ' + h(bsiDdMm(r.luc_gui)) + '</div>' +
      (r.tep ? '<a href="' + h(r.tep) + '" target="_blank" rel="noopener" style="display:inline-block;margin-top:4px;font-size:13px;min-height:44px;line-height:44px">📎 Xem tệp hợp đồng</a>' : '') +
      (r.ly_do && r.trang_thai !== 'Đã duyệt' ? '<div style="font-size:13px;color:#b42318;margin-top:2px">' + h(r.ly_do) + '</div>' : '') +
      (xemVon && r.trang_thai === 'Chờ Kế toán duyệt' ? '<div data-ghddg="' + h(r.name) + '" style="min-height:66px;box-sizing:border-box;margin-top:9px;padding:10px 12px;border-radius:12px;background:rgba(148,163,184,.14)"><span style="font-size:13px;color:#475467">Đang so với giá vốn...</span></div>' : '') +
      (duyet && r.trang_thai === 'Chờ Kế toán duyệt' ? '<div style="display:flex;gap:8px;margin-top:9px">' +
        '<button class="btn gh" data-ghdtra="' + h(r.name) + '" style="margin:0;flex:1">Trả lại</button>' +
        '<button class="btn" data-ghdok="' + h(r.name) + '" style="margin:0;flex:1.4">Duyệt giá ' + money(r.gia) + ' đ</button></div>' : '') +
      (xemVon && r.trang_thai === 'Chờ Kế toán duyệt' ? '<div data-ghdct="' + h(r.name) + '"></div>' : '') + '</div>';
  }).join('') : '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🤝</div><div>' +
    (GHD.tim ? 'Không có giá hợp đồng nào khớp ô tìm.' : GHD.tt === 'Chờ Kế toán duyệt' ? 'Không có giá hợp đồng nào chờ duyệt. Giá Sales gửi không thấp hơn bảng mức sàn thì áp ngay, không qua đây.' : 'Không có giá hợp đồng nào ở bộ lọc này.') + '</div></div></div>';
  if (!duyet) html += '<div style="font-size:13px;color:#92400e;margin:4px 16px 12px;line-height:1.5">Bạn xem được, chỉ Kế toán duyệt hoặc trả lại.</div>';
  var than = frame(tieuDe, html);
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'tt') GHD.tt = k || '';
    else if (ho === 'kh') GHD.khach = k || '';
    else if (ho === 'ky') GHD.ky = k || '';
    else if (ho === 'tim') GHD.tim = k || '';
    go(scrGiaHdCho, true);
  });
  ghdTaiDanhGia(than, conMan, giu);
  than.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-ghdok]');
    if (t) {
      var r = rows.filter(function (x) { return x.name === t.getAttribute('data-ghdok'); })[0];
      if (!r || !(await confirmSheet('Duyệt giá ' + money(r.gia) + ' đ?', (r.ten_khach || r.khach) + ' trả ' + money(r.gia) + ' đ cho ' + (r.ten_mon || r.mon) +
        ' từ ' + bsiDdMm(r.tu_ngay) + '. Đơn đã đặt giữ giá cũ.', 'Duyệt giá ' + money(r.gia) + ' đ'))) return;
      t.disabled = true;
      if (!(await bsiGoi('vagabond.gia_si.duyet_hd', { name: r.name }, 'Đã duyệt giá ' + (r.ten_mon || r.mon) + '. Sales nhận tin Zalo.', scrGiaHdCho))) t.disabled = false;
      return;
    }
    t = e.target.closest('[data-ghdtra]');
    if (t) {
      var dg = giu.dong[t.getAttribute('data-ghdtra')] || {};
      var ly = await promptSheet('Lý do trả lại (Sales đọc để sửa)', 'Ví dụ giá thấp quá so với lượng đặt', '', dg.ly_do_tra || '');
      if (!ly) return;
      await bsiGoi('vagabond.gia_si.tra_lai_hd', { name: t.getAttribute('data-ghdtra'), ly_do: ly }, 'Đã trả lại. Sales nhận tin Zalo.', scrGiaHdCho);
    }
  });
}

/* ==========================================================================
   v956 TÌM KHÁCH SỈ (tim_khach_si.py, anh Việt 22/12/2026): quán đang chào bánh sỉ.
   Mỗi quán một người phụ trách, một ngày hẹn; đổi trạng thái bằng cách ghi lần liên hệ.
   Hàm vẽ brf*, kmk* nằm ở 75-bai-dang.js.
   ========================================================================== */
var TKS = { cai: null, tt: 'mo', ai: '', hen: '', tim: '', trang: 1, f: null, g: null };
var tksKhoiPhuc = null;
var TKS_MAU = { 'Chưa gọi': 'n', 'Đã liên hệ': 'w', 'Dùng thử': 'w', 'Đã đặt': 'g', 'Không hợp': 'n' };
var TKS_LINK = 'https://thevagabondpatisserie.com/banh-si';

/* Địa chỉ /tim-khach-si?mo=<mã> từ tin Zalo: mở thẳng đúng quán. THUẦN. */
function tksMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/tim-khach-si') return '';
  var mo = '';
  try { mo = String(new URLSearchParams(String(tim || '')).get('mo') || '').trim(); } catch (e) { return ''; }
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var TKS_MO = '';
try { TKS_MO = tksMoTuDiaChi(location.search, location.pathname); } catch (eTksMo) { TKS_MO = ''; }

function tksDangTheo(tt) { return tt !== 'Đã đặt' && tt !== 'Không hợp'; }
/* 'Hẹn hôm nay', 'Trễ hẹn 2 ngày', 'Hẹn T6 25/12'. THUẦN. */
function tksHen(iso, con) {
  if (!iso) return '';
  return con < 0 ? 'Trễ hẹn ' + (-con) + ' ngày' : con === 0 ? 'Hẹn hôm nay' : con === 1 ? 'Hẹn ngày mai' : 'Hẹn ' + brfNgay(iso);
}
/* Ô còn thiếu trên form, cùng luật với tim_khach_si.thieu. THUẦN. */
function tksThieu(f, homNay) {
  var ra = [];
  if (String(f.ten || '').trim().length < 2) ra.push('Tên quán');
  if (!f.kieu) ra.push('Kiểu quán');
  if (tksDangTheo(f.tt)) {
    if (!f.ngay_hen) ra.push('Ngày hẹn liên hệ');
    else if (f.ngay_hen < homNay && f.ngay_hen !== (f.goc || {}).ngay_hen) ra.push('Ngày hẹn liên hệ (ngày đã qua)');
  }
  if (!f.phu_trach) ra.push('Người phụ trách');
  return ra;
}
async function tksCai() {
  if (!TKS.cai) TKS.cai = await api('vagabond.tim_khach_si.cai_dat', {});
  return TKS.cai;
}

/* ---------------- danh sách ---------------- */
function tksCongCu(kq) {
  return { ma: 'tks',
    ho: [
      { k: 'tt', nhieu: 1, ds: [['mo', 'Đang theo'], ['Chưa gọi', 'Chưa gọi'], ['Đã liên hệ', 'Đã liên hệ'], ['Dùng thử', 'Dùng thử'], ['Đã đặt', 'Đã đặt'], ['Không hợp', 'Không hợp']].map(function (x) { return { k: x[0], ten: x[1] }; }),
        dem: kq.dem_tt, chon: TKS.tt, tatCa: 'Mọi trạng thái', mau: '#0d9488' },
      { k: 'hen', ds: [{ k: 'toi_hen', ten: 'Tới hẹn' }, { k: '7_ngay', ten: '7 ngày tới' }], dem: kq.dem_hen, chon: TKS.hen, tatCa: 'Mọi ngày hẹn', mau: '#b45309' },
      { k: 'ai', ds: [{ k: 'toi', ten: 'Của tôi' }], dem: kq.dem_ai, chon: TKS.ai, tatCa: 'Mọi người' }
    ],
    tim: { gt: TKS.tim, goiY: 'Tìm tên quán, khu vực, số điện thoại' } };
}
function tksDong(r) {
  return '<div class="brf-d" role="button" tabindex="0" data-phim="1" data-tks="' + h(r.name) + '"><div style="flex:1;min-width:0"><div class="brf-t">' + h(r.ten) + '</div>' +
    '<div class="brf-c" style="gap:6px;margin-top:6px"><span class="st brf-tt ' + (TKS_MAU[r.trang_thai] || 'n') + '">' + h(r.trang_thai) + '</span>' +
    (r.ngay_hen ? '<span class="st brf-tt ' + (r.con_ngay < 0 ? 'r' : r.con_ngay === 0 ? 'w' : 'n') + '">' + h(tksHen(r.ngay_hen, r.con_ngay)) + '</span>' : '') + '</div>' +
    '<div class="brf-p">' + h([r.kieu, r.khu_vuc, r.ten_phu_trach].filter(Boolean).join(' · ')) + '</div>' +
    '<div class="brf-p" style="margin-top:0">' + h([r.lien_he_cuoi ? 'Liên hệ gần nhất ' + brfNgay(r.lien_he_cuoi) : 'Chưa liên hệ lần nào', r.uoc_mua ? 'ước ' + money(r.uoc_mua) + ' đ/tháng' : ''].filter(Boolean).join(' · ')) + '</div></div></div>';
}
async function scrTks() {
  if (TKS_MO) {
    var mo = TKS_MO; TKS_MO = '';
    return go(function () { return scrTksXem(mo); });
  }
  var tieu = 'Tìm khách sỉ', con = vgbManNay(scrTks), kq;
  kmkCss();
  brfTai(tieu, 'Đang đọc danh sách quán...');
  try { kq = await api('vagabond.tim_khach_si.danh_sach', { trang_thai: TKS.tt, ai: TKS.ai, hen: TKS.hen, tim: TKS.tim, trang: TKS.trang }); }
  catch (e) { if (con()) brfLoi(tieu, e, function () { scrTks(); }); return; }
  if (!con()) return;
  var cc = tksCongCu(kq), trong = !(kq.dem_tt || {}).tat_ca && !TKS.ai && !TKS.hen && !TKS.tim, coLoc = TKS.ai || TKS.hen || TKS.tim || TKS.tt !== 'mo';
  var html = dsCongCu(cc) + (kq.uoc ? '<div class="brf-g" style="margin:0 2px 10px">Các quán đang theo trong danh sách này ước mua ' + money(kq.uoc) + ' đ mỗi tháng.</div>' : '') +
    (kq.ds.length ? '<div class="card" style="padding:2px 14px">' + kq.ds.map(tksDong).join('') + '</div>'
      : '<div class="emp"><div class="e1">☕</div><div class="e2">' + (trong ? 'Chưa có quán nào. Bấm Thêm quán để ghi quán đầu tiên bạn định chào bánh.'
        : coLoc ? 'Không có quán khớp bộ lọc. Bấm Mọi trạng thái, Mọi ngày hẹn, Mọi người hoặc xoá ô tìm.' : 'Không còn quán nào đang theo. Bấm Thêm quán, hoặc Mọi trạng thái để xem quán đã đóng.') + '</div></div>') +
    (kq.trang > 1 || kq.con_nua ? '<div class="brf-f" style="margin-top:10px"><button class="btn gh" id="tksTruoc"' + (kq.trang > 1 ? '' : ' disabled') + '>Trang trước</button>' +
      '<button class="btn gh" id="tksSau"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame(tieu, html, { footer: '<button class="btn" id="tksMoi" style="margin:0">＋ Thêm quán</button>' });
  b.onclick = function (e) {
    var t = e.target.closest('[data-tks]');
    if (t) { var ma = t.getAttribute('data-tks'); go(function () { return scrTksXem(ma); }); }
  };
  brfNut(b, 'tksMoi', tksMoi);
  brfNut(b, 'tksTruoc', function () { TKS.trang = Math.max(1, kq.trang - 1); scrTks(); });
  brfNut(b, 'tksSau', function () { TKS.trang = kq.trang + 1; scrTks(); });
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'tt' || k === 'ai' || k === 'hen' || k === 'tim') TKS[k] = v || '';
    TKS.trang = 1;
    scrTks();
  });
}

/* ---------------- thêm, sửa quán ---------------- */
var TKS_O = { ten: 'Tên quán', khu_vuc: 'Khu vực', kieu: 'Kiểu quán', sdt: 'Số điện thoại', nguoi_lien_he: 'Người liên hệ', ban_do: 'Link bản đồ', uoc_mua: 'Ước mua mỗi tháng', ngay_hen: 'Ngày hẹn liên hệ', phu_trach: 'Người phụ trách' };
function tksKhoa() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 10); }
function tksTrang() { return { name: '', ban_luu: 0, khoa: tksKhoa(), tt: 'Chưa gọi', ten: '', khu_vuc: '', kieu: '', sdt: '', nguoi_lien_he: '', ban_do: '', uoc_mua: '', ngay_hen: '', phu_trach: '', goc: null }; }
function tksMoi() { TKS.f = Object.assign(tksTrang(), { ngay_hen: brfCong(today(), 1) }); go(function () { return scrTksSoan(''); }); }
function tksTu(d) { var r = {}; Object.keys(TKS_O).forEach(function (k) { r[k] = k === 'uoc_mua' ? (d[k] ? money(d[k]) : '') : String(d[k] || ''); }); return r; }
function tksSua(d) { TKS.f = Object.assign(tksTrang(), tksTu(d), { name: d.name, ban_luu: d.ban_luu, tt: d.trang_thai, goc: tksTu(d) }); go(function () { return scrTksSoan(d.name); }); }
/* Người khác vừa đổi quán này: ô chưa đụng lấy bản mới, ô đã gõ giữ nguyên; trả tên ô hai bên cùng đổi. THUẦN. */
function tksGhep(f, d) {
  var moi = tksTu(d), goc = f.goc || {}, chung = [];
  Object.keys(TKS_O).forEach(function (k) {
    if (String(f[k] || '') === String(goc[k] || '')) f[k] = moi[k];
    else if (moi[k] !== String(goc[k] || '') && moi[k] !== String(f[k] || '')) chung.push(TKS_O[k]);
  });
  f.goc = moi; f.ban_luu = d.ban_luu; f.tt = d.trang_thai;
  return chung;
}
function tksDoc() {
  var f = TKS.f; if (!f) return;
  [['tksTen', 'ten'], ['tksKv', 'khu_vuc'], ['tksSdt', 'sdt'], ['tksNlh', 'nguoi_lien_he'], ['tksBd', 'ban_do'], ['tksUoc', 'uoc_mua']].forEach(function (x) { var o = document.getElementById(x[0]); if (o) f[x[1]] = o.value; });
}
function scrTksSoan(ma) {
  ma = ma || '';
  var tieu = ma ? 'Sửa thông tin quán' : 'Thêm quán', con = vgbManNay(scrTksSoan);
  kmkCss();
  if (tksKhoiPhuc) { TKS.f = Object.assign(tksTrang(), tksKhoiPhuc); tksKhoiPhuc = null; }
  if (!TKS.f || (TKS.f.name || '') !== ma) {
    if (ma) return go(function () { return scrTksXem(ma); }, true);
    TKS.f = Object.assign(tksTrang(), { ngay_hen: brfCong(today(), 1) });
  }
  if (!TKS.cai) {
    brfTai(tieu, 'Đang mở...');
    return tksCai().then(function () { if (con()) scrTksSoan(ma); }, function (e) { if (con()) brfLoi(tieu, e, function () { scrTksSoan(ma); }); });
  }
  var f = TKS.f, c = TKS.cai;
  if (!ma && !f.phu_trach && c.nguoi.some(function (x) { return x.user === S.user; })) f.phu_trach = S.user;
  var pt = c.nguoi.filter(function (x) { return x.user === f.phu_trach; })[0];
  var html = '<div class="card" style="padding:14px">' + kmkO('tksTen', 'Tên quán', f.ten, 'Ví dụ: Cà phê Góc Phố') +
    '<div class="brf-n">Kiểu quán</div><div class="brf-c">' + c.kieu.map(function (x) { return posChipNut('data-tksk="' + h(x) + '"', h(x), f.kieu === x, false, '#0d9488'); }).join('') + '</div>' +
    kmkO('tksKv', 'Khu vực <span>(quận, phường hoặc tên đường)</span>', f.khu_vuc, 'Ví dụ: Thảo Điền') +
    kmkO('tksSdt', 'Số điện thoại <span>(nếu có)</span>', f.sdt, 'Số của quán hoặc người quản lý').replace('<input ', '<input type="tel" ') +
    kmkO('tksNlh', 'Người liên hệ <span>(nếu biết)</span>', f.nguoi_lien_he, 'Tên, chức vụ ở quán') +
    kmkO('tksBd', 'Link Google Maps <span>(nếu có)</span>', f.ban_do, 'Dán link từ Google Maps') +
    kmkO('tksUoc', 'Ước mua mỗi tháng <span>(đồng, nếu đoán được)</span>', f.uoc_mua, 'Ví dụ: 5.000.000', 'tien') +
    (tksDangTheo(f.tt) ? '<div class="brf-n">Ngày hẹn liên hệ</div>' + brfOChon('tksHen', f.ngay_hen ? kmkNgayNam(f.ngay_hen) : '', 'Chọn ngày') + '<div class="brf-g">08:20 sáng ngày đó người phụ trách nhận tin nhắc.</div>' : '') +
    '<div class="brf-n">Người phụ trách</div>' + brfOChon('tksPt', pt ? pt.ten : '', 'Chọn người phụ trách', pt ? [pt.chuc_danh, pt.bo_phan].filter(Boolean).join(' · ') : '') + '</div>';
  var b = frame(tieu, html, { footer: '<button class="btn" id="tksLuu" style="margin:0">' + (ma ? 'Lưu' : 'Thêm quán') + '</button>' });
  var veLai = function () { tksDoc(); scrTksSoan(ma); };
  b.oninput = tksDoc;
  b.onclick = function (e) { var t = e.target.closest('[data-tksk]'); if (t) { f.kieu = t.getAttribute('data-tksk'); veLai(); } };
  brfNut(b, 'tksHen', function () {
    tksDoc();
    hoiNgay(f.ngay_hen || brfCong(today(), 1), 'Ngày hẹn liên hệ').then(function (v) { if (v && TKS.f === f) { f.ngay_hen = v; if (con()) veLai(); } });
  });
  brfNut(b, 'tksPt', function () {
    tksDoc();
    sheet('Người phụ trách', c.nguoi.map(function (x) { return { value: x.user, label: x.ten, phu: [x.chuc_danh, x.bo_phan].filter(Boolean).join(' · ') }; }), f.phu_trach, function (it) { f.phu_trach = it.value; if (TKS.f === f && con()) veLai(); }, 'tim');
  });
  brfNut(b, 'tksLuu', tksLuu);
}
async function tksLuu() {
  tksDoc();
  var f = TKS.f, thieu = tksThieu(f, today()), top = S.stack[S.stack.length - 1], d, o = {};
  if (thieu.length) return toast('Còn thiếu: ' + thieu.join(', ') + '.', 5000);
  if (TKS.dangLuu) return;
  Object.keys(TKS_O).forEach(function (k) { o[k] = f[k]; });
  TKS.dangLuu = 1; busy(true);
  try {
    d = f.name ? await api('vagabond.tim_khach_si.sua', { ma: f.name, ban_luu: f.ban_luu, du_lieu: JSON.stringify(o) })
      : await api('vagabond.tim_khach_si.tao', { du_lieu: JSON.stringify(o), khoa_tao: f.khoa });
  } catch (e) { busy(false); TKS.dangLuu = 0; return baoTin(errMsg(e)); }
  busy(false); TKS.dangLuu = 0;
  if (TKS.f !== f) return;
  /* Đã rời form trong lúc chờ: giữ kết quả, không dựng hay lùi màn đang xem (cùng loại Codex #940). */
  var roi = S.stack[S.stack.length - 1] !== top;
  if (d.xung_dot) {
    var chung = tksGhep(f, d);
    if (roi) return toast('Quán vừa được đổi ở máy khác nên chưa lưu. Mở lại quán để sửa tiếp.', 5000);
    scrTksSoan(f.name);
    return baoTin('Người khác vừa đổi quán này nên chưa lưu. Chữ bạn đang sửa vẫn còn' + (chung.length ? '; hai bên cùng đổi: ' + chung.join(', ') + '. Bấm Lưu lần nữa thì lấy bản của bạn.' : ', ô kia đã lấy bản mới. Xem lại rồi bấm Lưu lần nữa.'));
  }
  TKS.f = null;
  toast(f.name ? 'Đã lưu thông tin quán.' : 'Đã thêm ' + d.ten + '.');
  if (roi) return;
  if (f.name) return back();
  var ma = d.name;
  go(function () { return scrTksXem(ma); }, true);
}

/* ---------------- một quán ---------------- */
async function scrTksXem(ma) {
  var con = vgbManNay(scrTksXem), d;
  kmkCss();
  brfTai('Tìm khách sỉ', 'Đang mở...');
  try { d = await api('vagabond.tim_khach_si.chi_tiet', { ma: ma }); }
  catch (e) { if (con()) brfLoi('Tìm khách sỉ', e, function () { scrTksXem(ma); }); return; }
  if (!con()) return;
  /* Quay lại đúng quán đang ghi dở lần liên hệ thì giữ chữ đã gõ. */
  if (TKS.g && TKS.g.ma !== ma) TKS.g = null;
  TKS.nkMo = false;
  tksVe(d);
}
/* Báo quán đã có mặt ở màn Khách sỉ web, để không chào lại hay quên duyệt. THUẦN. */
function tksChuSi(si) {
  if (!si) return '';
  if (si.khach) return 'Số này đã là khách sỉ của tiệm: ' + si.khach + '.';
  if (si.dang_ky === 'Chờ duyệt') return 'Quán đã đăng ký trên trang Khách sỉ, đang chờ Sales duyệt.';
  if (si.dang_ky) return 'Quán từng đăng ký trên trang Khách sỉ: ' + si.dang_ky.toLowerCase() + '.';
  return '';
}
var TKS_KQ = [['Đã liên hệ', 'Quán còn cân nhắc, hẹn gọi lại'], ['Dùng thử', 'Quán nhận bánh thử, hẹn hỏi lại sau khi thử'], ['Đã đặt', 'Quán chốt mua, thôi nhắc'], ['Không hợp', 'Quán không mua, ghi rõ vì sao']];
function tksForm(g) {
  var kq = TKS_KQ.filter(function (x) { return x[0] === g.kq; })[0];
  return '<div class="card" id="tksFg" style="padding:14px;border:1.5px solid #0d9488"><div class="brf-n">Kết quả lần này</div><div class="brf-c">' + TKS_KQ.map(function (x) { return posChipNut('data-tkskq="' + x[0] + '"', x[0], g.kq === x[0], false, '#0d9488'); }).join('') + '</div>' +
    '<div class="brf-g">' + h(kq ? kq[1] + '.' : 'Chọn một kết quả.') + '</div>' +
    '<label class="brf-n" for="tksGc" style="display:block">' + (g.kq === 'Không hợp' ? 'Vì sao không hợp' : 'Quán nói gì') + '</label><textarea class="nt" id="tksGc" rows="3" style="margin:0" placeholder="Ví dụ: muốn thử croissant, hỏi giao trước 7 giờ">' + h(g.chu) + '</textarea>' +
    (g.kq && tksDangTheo(g.kq) ? '<div class="brf-n">Hẹn gọi lại</div><div class="brf-c">' + [[1, 'Ngày mai'], [3, '3 ngày nữa'], [7, 'Tuần sau']].map(function (x) { var n = brfCong(today(), x[0]); return posChipNut('data-tksn="' + n + '"', x[1], g.hen === n, false, '#0d9488'); }).join('') + '</div><div style="height:8px"></div>' +
      brfOChon('tksGh', g.hen ? kmkNgayNam(g.hen) : '', 'Chọn ngày khác') : '') +
    '<div class="brf-f" style="margin-top:14px"><button class="btn gh" id="tksGt">Thôi</button><button class="btn" id="tksGl">Lưu lần liên hệ</button></div></div>';
}
/* Nhật ký dài (luật 17): ba lần gần nhất, phần trước đếm số và bấm mới mở; vẽ lại màn vẫn giữ đang mở. THUẦN. */
function tksGonNk(ds) {
  if (ds.length <= 3) return ds.join('');
  return ds.slice(0, 3).join('') + '<details id="tksNk"' + (TKS.nkMo ? ' open' : '') + '><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Xem ' + (ds.length - 3) + ' lần trước</summary>' + ds.slice(3).join('') + '</details>';
}
function tksVe(d) {
  var g = TKS.g, theo = tksDangTheo(d.trang_thai), si = tksChuSi(d.si), con = d.ngay_hen ? Math.round((Date.parse(d.ngay_hen) - Date.parse(today())) / 864e5) : null, tel = String(d.sdt || '').replace(/[^0-9+]/g, '');
  var docG = function () { var o = document.getElementById('tksGc'); if (g && o) g.chu = o.value; }, ve = function () { docG(); tksVe(d); };
  var bd = /^https?:\/\//.test(d.ban_do || '') ? d.ban_do : '';
  var html = '<div class="card" style="padding:14px"><div class="brf-c" style="gap:6px"><span class="st brf-tt ' + (TKS_MAU[d.trang_thai] || 'n') + '">' + h(d.trang_thai) + '</span>' +
    (d.ngay_hen ? '<span class="st brf-tt ' + (con < 0 ? 'r' : con === 0 ? 'w' : 'n') + '">' + h(tksHen(d.ngay_hen, con)) + '</span>' : '') + '</div>' +
    '<div class="brf-t" style="font-size:17px;margin-top:10px">' + h(d.ten) + '</div><div class="brf-p">' + h([d.kieu, d.khu_vuc].filter(Boolean).join(' · ')) + '</div>' +
    '<div class="kmk-2"><div>Phụ trách<b>' + h(d.ten_phu_trach) + '</b></div><div>Ước mua mỗi tháng<b>' + (d.uoc_mua ? money(d.uoc_mua) + ' đ' : 'Chưa ghi') + '</b></div></div>' +
    (d.nguoi_lien_he || d.sdt ? '<div class="kmk-2"><div>Người liên hệ<b>' + h(d.nguoi_lien_he || 'Chưa biết') + '</b></div><div>Điện thoại<b>' + h(d.sdt || 'Chưa có') + '</b></div></div>' : '') +
    '<div class="brf-c" style="margin-top:12px">' + (tel ? '<a class="btn gh brf-nho" href="tel:' + h(tel) + '" style="text-decoration:none">Gọi</a>' : '') +
    (bd ? '<a class="btn gh brf-nho" href="' + h(bd) + '" target="_blank" rel="noopener noreferrer" style="text-decoration:none">Bản đồ</a>' : '') +
    '<button class="btn gh brf-nho" id="tksChep">Chép link đăng ký sỉ</button><button class="btn gh brf-nho" id="tksSua">Sửa</button></div></div>';
  if (si) html += '<div class="card" style="padding:12px 14px;background:#ecfdf3;border:1.5px solid #abefc6"><div style="font-size:14px;color:#085d3a;line-height:1.5">' + h(si) + '</div>' +
    (coQuyenBsiSales() ? '<button class="btn gh brf-nho" id="tksSi" style="margin-top:8px">Mở Khách sỉ web</button>' : '') + '</div>';
  else if (d.trang_thai === 'Đã đặt') html += '<div class="card" style="padding:12px 14px"><div style="font-size:14px;line-height:1.5">Quán chưa có tài khoản đặt sỉ. Bấm Chép link đăng ký sỉ gửi quán; quán đăng ký bằng số điện thoại ở trên thì chỗ này tự báo.</div></div>';
  html += (g ? tksForm(g) : '') + '<div class="card" style="padding:14px"><div class="brf-n" style="margin-top:0">Nhật ký (' + d.nhat_ky.length + ')</div>' + tksGonNk(d.nhat_ky.map(function (x) {
    return '<div class="brf-r"><div style="flex:1;min-width:0">' + (x.kq ? '<span class="st brf-tt ' + (TKS_MAU[x.kq] || 'n') + '">' + h(x.kq) + '</span>' : '') +
      '<div style="font-size:15px;line-height:1.5;margin-top:' + (x.kq ? 6 : 0) + 'px;white-space:pre-line;overflow-wrap:anywhere">' + h(x.chu) + '</div><div class="brf-g" style="margin-top:2px">' + h([brfNgay(x.luc) + ' ' + String(x.luc || '').slice(11, 16), x.nguoi, x.hen ? 'hẹn ' + brfNgay(x.hen) : ''].filter(Boolean).join(' · ')) + '</div></div></div>';
  })) + '</div>';
  var b = frame('Tìm khách sỉ', html, g ? null : { footer: '<button class="btn" id="tksGhi" style="margin:0">' + (theo ? 'Ghi lần liên hệ' : 'Liên hệ lại quán này') + '</button>' });
  b.oninput = docG;
  b.onclick = function (e) {
    var t;
    if (!g) return;
    if ((t = e.target.closest('[data-tkskq]'))) { g.kq = t.getAttribute('data-tkskq'); return ve(); }
    if ((t = e.target.closest('[data-tksn]'))) { g.hen = t.getAttribute('data-tksn'); return ve(); }
  };
  var nk = document.getElementById('tksNk'); if (nk) nk.ontoggle = function () { TKS.nkMo = nk.open; };
  brfNut(b, 'tksGhi', function () { TKS.g = { ma: d.name, kq: '', chu: '', hen: '', khoa: tksKhoa() }; tksVe(d); });
  brfNut(b, 'tksGt', function () { TKS.g = null; tksVe(d); });
  brfNut(b, 'tksGh', function () { docG(); hoiNgay(g.hen || brfCong(today(), 3), 'Hẹn gọi lại ngày nào').then(function (v) { if (v && TKS.g === g && document.getElementById('tksFg')) { g.hen = v; ve(); } }); });
  brfNut(b, 'tksGl', function () { docG(); tksGhiLan(d, g); });
  brfNut(b, 'tksSua', function () { tksSua(d); });
  brfNut(b, 'tksSi', function () { go(scrKhachSiWeb); });
  brfNut(b, 'tksChep', async function () {
    try { await navigator.clipboard.writeText(TKS_LINK); toast('Đã chép link đăng ký sỉ, dán vào tin nhắn gửi quán.', 3000); }
    catch (e) { baoTin('Chép tay link này gửi quán: ' + TKS_LINK); }
  });
}
async function tksGhiLan(d, g) {
  if (!g.kq) return toast('Chọn kết quả của lần liên hệ.');
  if (String(g.chu || '').trim().length < 3) return toast(g.kq === 'Không hợp' ? 'Ghi vì sao quán không hợp.' : 'Ghi ngắn quán nói gì.');
  if (tksDangTheo(g.kq) && !g.hen) return toast('Chọn ngày hẹn gọi lại.');
  if (TKS.dangGhi) return;
  var con = vgbManNay(), r;
  TKS.dangGhi = 1; busy(true);
  try { r = await api('vagabond.tim_khach_si.lien_he', { ma: d.name, ket_qua: g.kq, noi_dung: g.chu, ngay_hen: tksDangTheo(g.kq) ? g.hen : '', khoa: g.khoa }); }
  catch (e) { busy(false); TKS.dangGhi = 0; return baoTin(errMsg(e)); }
  busy(false); TKS.dangGhi = 0;
  if (TKS.g === g) TKS.g = null;
  toast(tksDangTheo(g.kq) ? 'Đã ghi, hẹn gọi lại ' + brfNgay(g.hen) + '.' : 'Đã ghi kết quả ' + g.kq + '.');
  if (con()) tksVe(r);
}
