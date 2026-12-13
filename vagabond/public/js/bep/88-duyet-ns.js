/* ==================== v703 Duyệt yêu cầu nhân sự (bản vẽ 2, màn 5) ====================

Mọi yêu cầu chờ duyệt ở một danh sách: ba hàng chip (trạng thái có đếm, loại, khoảng ngày),
thẻ đủ thông tin để quyết ngay (phép còn, số lần trong tháng, lý do, cảnh báo ca thiếu người).
Từ chối bắt ghi lý do. Quản lý chỉ thấy bộ phận, điểm mình phụ trách; Kế toán, giám đốc thấy
mọi nơi (máy chủ lọc ở yeu_cau_ns.ds_duyet). Không có ô gõ ngoài hộp lý do nên không cần nháp. */

var dyS = { tt: 'cho', nhom: '', khoang: 'tuan' };
var dyKq = null;
var DY_NHOM = [['', 'Tất cả'], ['nghi', 'Nghỉ'], ['muon_som', 'Đi muộn, về sớm'], ['doi_ca', 'Đổi ca, làm thay'], ['cham_cong', 'Chấm công'], ['thiet_bi', 'Thiết bị, khuôn mặt']];

/* THUẦN: lọc thẻ duyệt theo chip. */
function dyLoc(dong, s, homNay, bo) {
  var tuan = ccDauTuan(homNay);
  return (dong || []).filter(function (r) {
    if (bo !== 'tt') {
      if (s.tt === 'cho' && !/^Chờ/.test(r.tt)) return false;
      if (s.tt === 'da_duyet' && r.tt !== 'Đã duyệt') return false;
      if (s.tt === 'tu_choi' && r.tt !== 'Từ chối') return false;
    }
    if (bo !== 'nhom' && s.nhom && r.nhom !== s.nhom) return false;
    if (bo !== 'khoang' && s.khoang) {
      if (s.khoang === 'hom_nay' && r.ngay !== homNay) return false;
      if (s.khoang === 'tuan' && (r.ngay < tuan || r.ngay > ccCong(tuan, 6))) return false;
      if (s.khoang === 'thang' && String(r.ngay).slice(0, 7) !== String(homNay).slice(0, 7)) return false;
    }
    return true;
  });
}

async function scrNsDuyet() {
  frame('Cấp quản lý duyệt đơn', ccCho('Đang đọc yêu cầu...'));
  try { dyKq = await api('vagabond.yeu_cau_ns.ds_duyet', {}); }
  catch (e) { var k0 = frame('Cấp quản lý duyệt đơn', ccLoi(errMsg(e), 'data-dythu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-dythu]')) go(scrNsDuyet, true); }; return; }
  dyVe();
}

function dyVe() {
  var kq = dyKq || { dong: [] }, s = dyS, hn = kq.hom_nay, dong = kq.dong || [];
  var dT = dyLoc(dong, s, hn, 'tt'), dN = dyLoc(dong, s, hn, 'nhom'), dK = dyLoc(dong, s, hn, 'khoang');
  var hT = [['cho', 'Chờ duyệt'], ['da_duyet', 'Đã duyệt'], ['tu_choi', 'Từ chối']].map(function (x) {
    return ccNutChip('data-dytt="' + x[0] + '"', x[1], dyLoc(dT, { tt: x[0] }, hn).length, s.tt === x[0], x[0] === 'tu_choi' ? '#b42318' : '#0d9488');
  }).join('');
  var hN = DY_NHOM.map(function (x) { return ccNutChip('data-dynhom="' + x[0] + '"', x[1], dyLoc(dN, { nhom: x[0] }, hn).length, s.nhom === x[0], '#4338ca'); }).join('');
  /* v801 #749 NS04: danh sách chỉ tải đơn có ngày trong 62 ngày trước và sau hôm nay; chip cuối ghi đúng phạm vi đó
     thay vì "Mọi lúc", và câu dưới hàng chip nói rõ khoảng ngày và đơn vị đếm (đơn, không phải ngày). */
  var hK = [['hom_nay', 'Hôm nay'], ['tuan', 'Tuần này'], ['thang', 'Tháng này'], ['', '±62 ngày']].map(function (x) {
    return ccNutChip('data-dykh="' + x[0] + '"', x[1], dyLoc(dK, { khoang: x[0] }, hn).length, s.khoang === x[0], '#075985');
  }).join('');
  var pv = kq.tu && kq.den ? 'Danh sách có đơn ngày ' + ccDm(kq.tu) + ' tới ' + ccDm(kq.den) + '. Số trên chip là số đơn.' : 'Số trên chip là số đơn.';
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + ccNhanHang('Trạng thái') + ccHang(hT) +
    ccNhanHang('Loại yêu cầu') + ccHang(hN) + ccNhanHang('Khoảng ngày') + ccHang(hK) +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(pv) + '</div></div>';
  var ds = dyLoc(dong, s, hn);
  var than = !dong.length ? '<div class="emp"><div class="e1">✅</div><div>Chưa có yêu cầu nào trong phạm vi bạn phụ trách.</div></div>' :
    (!ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có yêu cầu nào khớp bộ lọc.</div><button type="button" class="btn gh" data-dybo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>' :
      dyNhom(ds).map(function (g) {
        if (g.luot) return dyTheNgay(g.luot);
        var r = g.don;
        var nut = +r.duyet ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' +
          '<button type="button" class="btn gh" data-dytc="' + h(r.ma) + '" data-dyban="' + h(r.ban_luu) + '" style="flex:1;min-height:48px;color:#b42318">Từ chối</button>' +
          '<button type="button" class="btn" data-dyok="' + h(r.ma) + '" data-dyban="' + h(r.ban_luu) + '" style="flex:1;min-height:48px">Duyệt</button></div>' : '';
        return '<div class="card" style="padding:14px 16px"><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' +
          '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0f2fe;color:#075985;font-weight:700">' + h(tdChuCai(r.ho_ten)) + '</span>' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ho_ten) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(r.noi || '') + '</div></div>' + ccChip(r.tt, r.mau) + '</div>' +
          '<div style="font-size:15px;font-weight:700;margin-top:10px">' + h(r.ten_loai + ' · ' + r.ten_ngay) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + h([r.tom_tat, r.phu, r.ly_do ? 'Lý do: ' + r.ly_do : ''].filter(Boolean).join(' · ')) + '</div>' +
          (r.canh_bao ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h(r.canh_bao) + '</div>' : '') +
          (r.ly_do_tu_choi ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h('Từ chối: ' + r.ly_do_tu_choi) + '</div>' : '') +
          (+r.co_anh ? '<button type="button" class="btn gh" data-dyanh="' + h(r.luot_cham) + '" style="margin-top:8px;min-height:44px">Xem ảnh lượt chấm</button>' : '') + nut + '</div>';
      }).join(''));
  /* v712: ở chip Đã duyệt có nút xuất Excel các đơn đã duyệt, theo khoảng ngày đang chọn. */
  var xuat = s.tt === 'da_duyet' ? nsNutXuat('data-dyxuat="1"', 'Xuất Excel đơn đã duyệt') : '';
  var k = frame('Cấp quản lý duyệt đơn', loc + xuat + than + '<div style="height:20px"></div>');
  k.onclick = dyBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = dyBam;
}

/* v801 #749 NS03, NS05: THUẦN. Gom thẻ đang hiện: các lượt Ca phát sinh cùng người, cùng ngày thành một thẻ ngày
   (giữ thứ tự xuất hiện), loại khác mỗi đơn một thẻ. Trả [{don}] hoặc [{luot: [đơn...]}]. */
function dyNhom(ds) {
  var ra = [], theo = {};
  (ds || []).forEach(function (r) {
    if (r.loai === 'phat_sinh' && r.khoa_ngay) {
      if (!theo[r.khoa_ngay]) { theo[r.khoa_ngay] = { luot: [] }; ra.push(theo[r.khoa_ngay]); }
      theo[r.khoa_ngay].luot.push(r);
    } else ra.push({ don: r });
  });
  ra.forEach(function (g) { if (g.luot) g.luot.sort(function (a, b) { return (+a.luot_so || 0) - (+b.luot_so || 0); }); });
  return ra;
}
/* THUẦN: chữ trên nút của một lượt, đủ để biết bấm vào lượt nào: "Duyệt lượt 2 · 13:00 - 17:00". */
function dyGioLuot(r) { return r.gio_ra ? (r.gio_vao || '?') + ' - ' + r.gio_ra : 'vào ' + (r.gio_vao || '?') + ', chưa có giờ ra'; }
function dyNhanNut(viec, r) {
  return viec + (+r.luot_tong > 1 ? ' lượt ' + r.luot_so : '') + ' · ' + dyGioLuot(r);
}
/* Một thẻ cho một người trong một ngày: đầu thẻ (tên, nơi làm, tổng giờ trong ngày), rồi từng lượt có giờ thực,
   giờ sửa, thời lượng, dấu hiệu, công dự kiến và nút riêng mang đúng mã của lượt. */
function dyTheNgay(ds) {
  var r0 = ds[0];
  var lyDo = ds.map(function (r) { return r.ly_do; }).filter(function (x, i, a) { return x && a.indexOf(x) === i; });
  var dauMau = { 'Chồng giờ': 'r', 'Lượt lặp': 'r', 'Thiếu giờ ra': 'r', 'Đang làm': 'b' };
  var luot = ds.map(function (r) {
    var nut = +r.duyet ? '<div style="display:flex;flex-direction:column;gap:8px;margin-top:10px">' +
      '<button type="button" class="btn" data-dyok="' + h(r.ma) + '" data-dyban="' + h(r.ban_luu) + '" data-dylich="' + h(r.ban_lich == null ? '' : r.ban_lich) + '" style="min-height:48px">' + h(dyNhanNut('Duyệt', r)) + '</button>' +
      '<button type="button" class="btn gh" data-dytc="' + h(r.ma) + '" data-dyban="' + h(r.ban_luu) + '" data-dylich="' + h(r.ban_lich == null ? '' : r.ban_lich) + '" style="min-height:48px;color:#b42318">' + h(dyNhanNut('Từ chối', r)) + '</button></div>' : '';
    var chamThat = (r.sua ? 'Giờ chấm: ' + [r.vao_cham ? 'vào ' + r.vao_cham : '', r.ra_cham ? 'ra ' + r.ra_cham : ''].filter(Boolean).join(', ') + '. Đã sửa: ' + r.sua + '.' : '');
    return '<div data-dyluot="' + h(r.ma) + '" style="border:1px solid var(--ui-line,#e4e7ec);border-radius:14px;padding:12px;margin-top:10px">' +
      '<div style="display:flex;flex-direction:row;align-items:flex-start;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;font-variant-numeric:tabular-nums">' +
      h((+r.luot_tong > 1 ? 'Lượt ' + r.luot_so + ' · ' : '') + dyGioLuot(r)) + '</div>' + ccChip(r.tt, r.mau) + '</div>' +
      /* Đang làm, Thiếu giờ ra đã là chip dấu hiệu bên dưới: dòng này chỉ nói thời lượng, không lặp trạng thái. */
      (r.giay_luot ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(dyDoDai(r.giay_luot) + (r.tt_luot === 'Đã ra' ? ' · Đã ra' : ' tới lúc mở danh sách')) + '</div>' : '') +
      (chamThat ? '<div style="font-size:13px;color:#b54708;margin-top:2px">' + h(chamThat) + '</div>' : '') +
      ((r.dau_hieu || []).length ? '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px">' + r.dau_hieu.map(function (d) { return ccChip(d, dauMau[d] || 'y'); }).join('') + '</div>' : '') +
      '<div style="font-size:13px;font-weight:700;margin-top:6px;color:' + (r.chu_cong ? 'var(--ui-ink,#101828)' : '#b54708') + '">' + h(r.chu_cong || r.ly_do_chua_tinh || '') + '</div>' +
      (r.ly_do_tu_choi ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h('Từ chối: ' + r.ly_do_tu_choi) + '</div>' : '') +
      (+r.co_anh ? '<button type="button" class="btn gh" data-dyanh="' + h(r.luot_cham) + '" style="margin-top:8px;min-height:44px">Xem ảnh lượt chấm</button>' : '') + nut + '</div>';
  }).join('');
  return '<div class="card" style="padding:14px 16px"><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' +
    '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0f2fe;color:#075985;font-weight:700">' + h(tdChuCai(r0.ho_ten)) + '</span>' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r0.ho_ten) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(r0.noi || '') + '</div></div></div>' +
    '<div style="font-size:15px;font-weight:700;margin-top:10px">' + h(r0.ten_loai + ' · ' + r0.ten_ngay) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + h(['Tổng đã ra trong ngày: ' + (r0.tong_ngay || '0 phút') + ' · ' + (+r0.luot_tong || ds.length) + ' lượt',
      lyDo.length ? 'Lý do: ' + lyDo.join('; ') : ''].filter(Boolean).join(' · ')) + '</div>' + luot + '</div>';
}
/* THUẦN: "4 giờ 17 phút" từ số giây, cắt xuống phút. */
function dyDoDai(giay) { var p = Math.floor((+giay || 0) / 60); return p < 60 ? p + ' phút' : Math.floor(p / 60) + ' giờ' + (p % 60 ? ' ' + (p % 60) + ' phút' : ''); }

var dyDang = 0;
async function dyBam(e) {
  var t;
  if ((t = e.target.closest('[data-dytt]'))) { dyS.tt = t.getAttribute('data-dytt'); dyVe(); return; }
  if ((t = e.target.closest('[data-dynhom]'))) { dyS.nhom = t.getAttribute('data-dynhom'); dyVe(); return; }
  if ((t = e.target.closest('[data-dykh]'))) { dyS.khoang = t.getAttribute('data-dykh'); dyVe(); return; }
  /* Tệp gồm đúng các đơn đang hiện ở chip Đã duyệt (cùng hàm lọc dyLoc với danh sách). */
  if (e.target.closest('[data-dyxuat]')) {
    nsXuat('don_da_duyet', { chi: dyLoc((dyKq || {}).dong || [], dyS, (dyKq || {}).hom_nay).map(function (r) { return r.ma; }) });
    return;
  }
  if (e.target.closest('[data-dybo]')) { dyS = { tt: 'cho', nhom: '', khoang: '' }; dyVe(); return; }
  if ((t = e.target.closest('[data-dyanh]'))) {
    try {
      var a = await api('vagabond.cham_cong.xem_anh', { luot: t.getAttribute('data-dyanh') });
      var hk = hopKhung('Ảnh lượt chấm', '<img src="' + a.anh + '" alt="Ảnh lượt chấm" style="width:100%;border-radius:12px">',
        '<button class="btn gh" data-hcx style="flex:1;margin:0;min-height:48px">Đóng</button>');
      hk.box.onclick = function (ev) { if (ev.target.closest('[data-hcx]') || ev.target.closest('.x')) hk.dong(); };
      hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
    } catch (er) { toast(errMsg(er), 4000); }
    return;
  }
  var viec = '', ma = '', ly = '', nut = null;
  if ((t = e.target.closest('[data-dyok]'))) {
    viec = 'duyet'; ma = t.getAttribute('data-dyok'); nut = t;
    /* v801 #749: lượt chồng giờ hay lặp với lượt khác trong ngày thì hỏi lại, nói rõ lượt nào. */
    var rr = ((dyKq || {}).dong || []).filter(function (x) { return x.ma === ma; })[0] || {};
    var dh = (rr.dau_hieu || []).filter(function (d) { return d === 'Chồng giờ' || d === 'Lượt lặp'; });
    if (dh.length && !(await confirmSheet(dyNhanNut('Duyệt', rr) + '?', 'Lượt này có dấu hiệu ' + dh.join(', ').toLowerCase() + ' với lượt khác cùng ngày. Kiểm giờ từng lượt trước khi duyệt.', 'Vẫn duyệt lượt này'))) return;
  }
  if ((t = e.target.closest('[data-dytc]'))) {
    ma = t.getAttribute('data-dytc'); nut = t;
    ly = await hoiChu('Từ chối yêu cầu', 'Lý do từ chối (nhân viên xem được)', '', {});
    if (ly == null) return;
    if (!String(ly).trim()) { toast('Ghi lý do từ chối.', 3000); return; }
    viec = 'tu_choi';
  }
  if (!viec || dyDang) return;
  dyDang = 1;
  try {
    var ts = { ma: ma, viec: viec, ly_do: ly };
    if (nut && nut.getAttribute('data-dyban') != null) ts.ban_luu = nut.getAttribute('data-dyban');
    if (nut && nut.getAttribute('data-dylich')) ts.ban_lich = nut.getAttribute('data-dylich');
    var r = await api('vagabond.yeu_cau_ns.xu_ly', ts);
    toast(+r.da_xu_ly ? 'Yêu cầu đã được người khác xử lý: ' + r.tt + '.' : (viec === 'duyet' ? (r.tt === 'Đã duyệt' ? 'Đã duyệt.' : 'Đã duyệt cấp 1, chờ Kế toán hoặc giám đốc.') : 'Đã từ chối.'), 3500);
    go(scrNsDuyet, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { dyDang = 0; }
}
