/* ==================== v703 Xếp lịch (bản vẽ 2, màn 6) ====================

Chọn điểm làm và bộ phận, xếp theo từng ngày trong tuần, chấm đỏ dưới ngày còn ca thiếu
người. Mỗi ca một thẻ: người đã xếp (bỏ bằng dấu ×), + Thêm người mở ô tìm tên; ai đã được
duyệt nghỉ hoặc đã có ca cùng giờ thì hiện mờ kèm lý do. Chép tuần trước, Gửi lịch cả tuần:
chưa gửi là Nháp, nhân viên chưa thấy. Máy chủ kiểm phạm vi, trùng giờ (cham_cong.py). */

var xepS = { tuan: '', diem: '', bo_phan: '', ngay: '', tat_ca: 0 };
var xepKq = null;
/* #762: số lượt đọc lịch; đổi tuần, điểm, bộ phận liên tiếp thì lượt trả muộn không ghi đè màn mới. */
var xepLuot = 0;

/* ---------- #762 chip Tất cả ở hàng Bộ phận (anh Việt 14/12/2026) ----------
   Tất cả là cờ lọc riêng (xepS.tat_ca), không phải mã bộ phận: xem mọi bộ phận được phép ở điểm đang
   chọn. v948: Gửi lịch, Chép tuần trước, Nhận hết làm được cho mọi bộ phận đang xem; Định biên từng ca,
   Mẫu lịch, Xuất Excel vẫn theo từng bộ phận. */
function xepTenBp(kq, ma) {
  var b = (kq.ds_bo_phan || []).filter(function (x) { return x.ma === ma; })[0];
  return b ? b.ten : (ma || 'Chưa có bộ phận');
}
/* THUẦN: các bộ phận một ca áp dụng trong phạm vi đang xem (ca chung: mọi bộ phận đang xem). */
function xepBpCuaCa(kq, c) {
  var xem = kq.ds_xem || [];
  return (c.bo_phan || []).length ? xem.filter(function (b) { return c.bo_phan.indexOf(b) >= 0; }) : xem.slice();
}
/* THUẦN: bản dữ liệu để vẽ khi xem Tất cả: tên ca kèm bộ phận, tên người kèm bộ phận, định biên
   từng ca ẩn (số người của ca chung cộng nhiều bộ phận không so được với định biên một bộ phận). */
function xepXem(kq) {
  if (!+kq.tat_ca) return kq;
  return Object.assign({}, kq, {
    ca: (kq.ca || []).map(function (c) {
      var bp = xepBpCuaCa(kq, c);
      return Object.assign({}, c, { so_nguoi: 0, _so_nguoi: +c.so_nguoi || 0,
        ten: c.ten + ' · ' + ((c.bo_phan || []).length ? bp.map(function (b) { return xepTenBp(kq, b); }).join(', ') : 'ca chung') });
    }),
    dong: (kq.dong || []).map(function (r) { return Object.assign({}, r, { ho_ten: r.ho_ten + ' · ' + xepTenBp(kq, r.bo_phan) }); })
  });
}
/* THUẦN: người chọn được cho một ca trong + Thêm người: đúng bộ phận của ca (ca chung: mọi người đang xem),
   mỗi nhân viên một dòng; trùng tên cùng bộ phận thì ghi thêm mã để phân biệt. */
function xepNguoiChoCa(kq, c, ngay) {
  var da = {}, ds = (kq.nhan_vien || []).filter(function (n) {
    if (da[n.nhan_vien]) return false;
    da[n.nhan_vien] = 1;
    return !(c.bo_phan || []).length || c.bo_phan.indexOf(n.bo_phan) >= 0;
  });
  var dem = {};
  ds.forEach(function (n) { var k = n.ho_ten + '|' + n.bo_phan; dem[k] = (dem[k] || 0) + 1; });
  return ds.map(function (n) {
    var ly = xepLyDo(kq, n.nhan_vien, ngay, c);
    var phu = [+kq.tat_ca ? xepTenBp(kq, n.bo_phan) : '', n.loai_nv || '', dem[n.ho_ten + '|' + n.bo_phan] > 1 ? n.nhan_vien : ''].filter(Boolean).join(' · ');
    return { value: n.nhan_vien, label: n.ho_ten + (ly ? ' (không thêm được)' : ''), phu: ly ? ly + (phu ? ' · ' + phu : '') : phu, mo: !!ly };
  });
}

/* THUẦN v948: đếm dòng theo bộ phận để hỏi lại trước khi gửi: "Phục vụ 5, Pha chế 3 và 2 bộ phận nữa". */
function xepDemBp(kq, tt) {
  var dem = {}, ds = (kq.dong || []).filter(function (r) { return r.trang_thai === tt; });
  ds.forEach(function (r) { dem[r.bo_phan] = (dem[r.bo_phan] || 0) + 1; });
  var ma = Object.keys(dem).sort(function (a, b) { return dem[b] - dem[a] || (xepTenBp(kq, a) < xepTenBp(kq, b) ? -1 : 1); });
  return { so: ds.length, chu: ma.slice(0, 4).map(function (b) { return xepTenBp(kq, b) + ' ' + dem[b]; }).join(', ') + (ma.length > 4 ? ' và ' + (ma.length - 4) + ' bộ phận nữa' : '') };
}

/* THUẦN: ngày trong tuần còn ca thiếu người (theo số người cần của ca). */
function xepThieu(kq, ngay) {
  /* #762: xem Tất cả thì ngày thiếu người khi có một bộ phận còn thiếu ở một ca, đếm như lúc chọn từng bộ phận. */
  if (+kq.tat_ca) return (kq.ca || []).some(function (c) {
    var can = c._so_nguoi != null ? c._so_nguoi : +c.so_nguoi;
    return can && xepBpCuaCa(kq, c).some(function (b) {
      return (kq.dong || []).filter(function (r) { return r.ngay === ngay && r.ca === c.ma && r.bo_phan === b && r.trang_thai !== 'Đã huỷ' && r.trang_thai !== 'Đăng ký'; }).length < can;
    });
  });
  return (kq.ca || []).some(function (c) {
    var co = (kq.dong || []).filter(function (r) { return r.ngay === ngay && r.ca === c.ma && r.trang_thai !== 'Đã huỷ' && r.trang_thai !== 'Đăng ký'; }).length;
    return +c.so_nguoi && co < +c.so_nguoi;
  });
}
/* THUẦN: lý do một người không thêm được vào ca (nghỉ, trùng giờ), rỗng là thêm được. */
function xepLyDo(kq, nv, ngay, ca) {
  if (((kq.nghi || {})[nv] || []).indexOf(ngay) >= 0) return 'Đã duyệt nghỉ ngày này';
  var a = ccPhut(ca.vao), b = ccPhut(ca.ra); if (b <= a) b += 1440;
  var trung = (kq.dong || []).filter(function (r) {
    if (r.nhan_vien !== nv || r.ngay !== ngay || r.trang_thai === 'Đã huỷ' || r.trang_thai === 'Đăng ký') return false;
    var c = ccPhut(r.gio_vao), d = ccPhut(r.gio_ra); if (d <= c) d += 1440;
    return a < d && c < b;
  });
  return trung.length ? 'Đã có ca ' + trung[0].gio_vao + ' - ' + trung[0].gio_ra : '';
}
function ccPhut(s) { var m = String(s || '').match(/^(\d{1,2}):(\d{2})/); return m ? +m[1] * 60 + +m[2] : 0; }

async function scrXepLich() {
  var luot = ++xepLuot, kq;
  frame('Xếp lịch', ccCho('Đang đọc lịch tuần...'));
  try { kq = await api('vagabond.cham_cong.xep_lich_xem', { tuan: xepS.tuan, diem: xepS.diem, bo_phan: xepS.tat_ca ? '' : xepS.bo_phan, tat_ca: xepS.tat_ca ? 1 : 0 }); }
  catch (e) { if (luot !== xepLuot) return; var k0 = frame('Xếp lịch', ccLoi(errMsg(e), 'data-xlthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-xlthu]')) go(scrXepLich, true); }; return; }
  if (luot !== xepLuot) return;
  xepKq = kq;
  xepS.tuan = xepKq.tuan; xepS.diem = xepKq.diem; xepS.tat_ca = +xepKq.tat_ca ? 1 : 0; xepS.bo_phan = xepS.tat_ca ? '' : xepKq.bo_phan;
  if (!xepS.ngay || xepS.ngay < xepS.tuan || xepS.ngay > ccCong(xepS.tuan, 6)) xepS.ngay = (xepKq.hom_nay >= xepS.tuan && xepKq.hom_nay <= ccCong(xepS.tuan, 6)) ? xepKq.hom_nay : xepS.tuan;
  xepVe();
}

function xepVe() {
  var kq = xepXem(xepKq || {}), s = xepS, tatCa = +kq.tat_ca;
  if (!(kq.ca || []).length) {
    var k0 = frame('Xếp lịch', '<div class="emp"><div class="e1">🗓️</div><div style="line-height:1.55">Chưa có ca làm việc nào cho bộ phận này. Kế toán khai ca ở Cài đặt chấm công, nhóm Ca làm việc.</div></div>' +
      xepLoc(kq));
    k0.onclick = xepBam;
    var vf0 = k0.parentNode && k0.parentNode.querySelector('.vf');
    if (vf0) vf0.onclick = xepBam;
    return;
  }
  var thu = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
  var ngay = '<div style="display:flex;flex-direction:row;gap:6px;margin:0 12px 8px">' + thu.map(function (t, i) {
    var d = ccCong(s.tuan, i), chon = d === s.ngay, thieu = xepThieu(kq, d);
    return '<button type="button" data-xlngay="' + d + '" aria-label="' + t + ' ' + ccDm(d) + (thieu ? ' còn thiếu người' : '') + '" style="flex:1;min-width:0;min-height:60px;border-radius:12px;border:1px solid #e4e7ec;' +
      'background:' + (chon ? '#0f2b46' : '#fff') + ';color:' + (chon ? '#fff' : 'var(--ui-ink,#101828)') + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer">' +
      '<span style="font-size:13px;opacity:.8">' + t + '</span><span style="font-size:16px;font-weight:700">' + d.slice(8) + '</span>' +
      '<span style="width:6px;height:6px;border-radius:50%;background:' + (thieu ? '#d92d20' : '#16a34a') + '"></span></button>';
  }).join('') + '</div>';
  var the = (kq.ca || []).map(function (c) {
    var ng = (kq.dong || []).filter(function (r) { return r.ngay === s.ngay && r.ca === c.ma && r.trang_thai !== 'Đã huỷ' && r.trang_thai !== 'Đăng ký'; });
    /* v706: người tự đăng ký ca này, chưa vào lịch. Nhận thì thành nháp, Gửi lịch cả tuần như cũ. */
    var dk = (kq.dong || []).filter(function (r) { return r.ngay === s.ngay && r.ca === c.ma && r.trang_thai === 'Đăng ký'; });
    var du = +c.so_nguoi ? ng.length >= +c.so_nguoi : true;
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px">' +
      '<div style="flex:1;font-size:15px;font-weight:700">' + h(c.ten + ' ' + c.vao + ' - ' + c.ra) + '</div>' +
      (+c.so_nguoi ? ccChip((du ? 'Đủ ' : 'Thiếu ' + (c.so_nguoi - ng.length) + ' · ') + ng.length + '/' + c.so_nguoi, du ? 'g' : 'r') : '') + '</div>' +
      '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + ng.map(function (r) {
        return '<span style="display:inline-flex;align-items:center;gap:4px;min-height:44px;padding:0 4px 0 12px;border-radius:999px;background:' + (r.trang_thai === 'Nháp' ? '#fffaeb' : '#eff8ff') + ';font-size:14px">' +
          h(r.ho_ten) + (r.trang_thai === 'Nháp' ? ' (nháp)' : '') + (+r.da_cham ? '' : '<button type="button" data-xlbo="' + h(r.ma) + '" aria-label="Bỏ ' + h(r.ho_ten) + '" style="border:0;background:none;min-width:44px;min-height:44px;font-size:18px;cursor:pointer">×</button>') + '</span>';
      }).join('') + '<button type="button" data-xlthem="' + h(c.ma) + '" style="min-height:44px;padding:0 14px;border-radius:999px;border:1px dashed #98a2b3;background:#fff;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">+ Thêm người</button></div>' +
      (dk.length ? '<div style="font-size:13px;font-weight:700;color:#b54708;margin-top:10px">ĐĂNG KÝ, CHƯA NHẬN</div>' + dk.map(function (r) {
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:48px;margin-top:4px;padding-left:12px;border-radius:12px;background:#fffaeb">' +
          '<span style="flex:1;min-width:0;font-size:14px;font-weight:700">' + h(r.ho_ten) + '</span>' +
          '<button type="button" data-xlnhan="' + h(r.ma) + '" style="min-height:44px;padding:0 14px;border:0;border-radius:999px;background:#0d9488;color:#fff;font-size:14px;font-weight:700;cursor:pointer">Nhận</button>' +
          '<button type="button" data-xlbo="' + h(r.ma) + '" aria-label="Bỏ đăng ký của ' + h(r.ho_ten) + '" style="min-width:44px;min-height:44px;border:0;background:none;font-size:18px;cursor:pointer">×</button></div>';
      }).join('') : '') + '</div>';
  }).join('');
  var nhap = (kq.dong || []).filter(function (r) { return r.trang_thai === 'Nháp'; }).length;
  var soDk = (kq.dong || []).filter(function (r) { return r.trang_thai === 'Đăng ký'; }).length;
  var bangDk = soDk ? '<div class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:10px;background:#fffaeb">' +
    '<div style="flex:1;min-width:0;font-size:14px;line-height:1.45"><b>' + soDk + ' ca nhân viên tự đăng ký</b> trong tuần, chưa vào lịch.</div>' +
    '<button type="button" class="btn" data-xlnhanhet="1" style="margin:0;width:auto;min-height:44px;padding:0 14px">Nhận hết</button></div>' : '';
  var tuan = '<div class="card" style="padding:6px 8px;display:flex;flex-direction:row;align-items:center"><button type="button" data-xltuan="-7" aria-label="Tuần trước" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">‹</button>' +
    '<div style="flex:1;text-align:center;font-size:15px;font-weight:700">Tuần ' + ccDm(s.tuan) + ' - ' + ccDm(ccCong(s.tuan, 6)) + '</div>' +
    '<button type="button" data-xltuan="7" aria-label="Tuần sau" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">›</button></div>';
  /* v712 (anh Việt 03/12): mẫu lịch để xếp ca nhanh. Xếp theo mẫu tạo lịch nháp, vẫn phải Gửi lịch cả tuần. */
  var soMau = (kq.mau || []).length;
  var mau = '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Mẫu lịch</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + (soMau ? soMau + ' mẫu đã lưu cho điểm và bộ phận này' : 'Chưa có mẫu. Xếp xong một tuần rồi bấm Lưu thành mẫu.') + '</div></div>' + ccChip(soMau ? soMau + ' mẫu' : 'Chưa có', soMau ? 'b' : 'x') + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px"><button type="button" data-xlmau="xep" style="flex:1;min-height:44px;padding:0 12px;border-radius:999px;border:1px solid #98a2b3;background:#fff;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer' + (soMau ? '' : ';opacity:.45') + '"' + (soMau ? '' : ' disabled') + '>Xếp theo mẫu</button>' +
    '<button type="button" data-xlmau="luu" style="flex:1;min-height:44px;padding:0 12px;border-radius:999px;border:1px solid #98a2b3;background:#fff;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">Lưu thành mẫu</button></div>' +
    (soMau ? '<button type="button" data-xlmau="xoa" style="width:100%;min-height:44px;margin-top:6px;border:0;background:none;color:#b42318;font-size:14px;font-weight:700;cursor:pointer">Xoá bớt mẫu</button>' : '') + '</div>';
  /* #762: xem Tất cả thì Mẫu lịch, Xuất Excel, định biên từng ca ẩn; lời giải thích là khối chỉ đọc nên thu một dòng, bấm mới mở,
     đặt DƯỚI các thẻ ca (luật 17 bep/AGENTS.md: không lấn chỗ + Thêm người). */
  var giuaTc = '<details class="card" data-xltcghi="1" style="padding:0 16px"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:700;color:#175cd3;cursor:pointer">Đang xem tất cả bộ phận · Xem cách dùng</summary>' +
    '<div style="font-size:13px;line-height:1.5;color:var(--ui-text-2,#475467);padding:0 0 12px">Thêm, bỏ người, Chép tuần trước, Nhận hết và Gửi lịch cả tuần làm cho mọi bộ phận đang xem ở điểm này. Định biên từng ca, Mẫu lịch và Xuất Excel làm theo từng bộ phận: chọn một bộ phận ở trên. Chấm đỏ dưới ngày là có bộ phận còn thiếu người.</div></details>';
  var k = frame('Xếp lịch', xepLoc(kq) + tuan + (tatCa ? '' : mau + nsNutXuat('data-xlxuat="1"', 'Xuất Excel lịch tuần')) + bangDk + ngay + the + (tatCa ? giuaTc : '') + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px">' +
    h(xepChanMan(kq.dong)) + '</div><div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-xlchep="1" style="flex:1;min-height:48px">Chép tuần trước</button>' +
      '<button type="button" class="btn" data-xlgui="1" style="flex:1;min-height:48px"' + (nhap ? '' : ' disabled') + '>Gửi lịch cả tuần</button></div>'
  });
  k.onclick = xepBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = xepBam;
}

function xepLoc(kq) {
  var s = xepS;
  var hD = (kq.ds_diem || []).map(function (d) { return ccNutChip('data-xldiem="' + h(d.ma) + '"', d.ten, null, s.diem === d.ma, '#0f2b46'); }).join('');
  /* #762: chip Tất cả đứng đầu hàng Bộ phận (khi được xếp từ hai bộ phận trở lên). */
  var hB = ((kq.ds_bo_phan || []).length > 1 ? ccNutChip('data-xlbptc="1"', 'Tất cả', null, !!s.tat_ca, '#4338ca') : '') +
    (kq.ds_bo_phan || []).map(function (b) { return ccNutChip('data-xlbp="' + h(b.ma) + '"', b.ten, null, !s.tat_ca && s.bo_phan === b.ma, '#4338ca'); }).join('');
  return '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + ccNhanHang('Điểm làm') +
    (hD ? ccHang(hD) : '<div style="font-size:13px;color:#b42318">Chưa khai điểm làm. Kế toán khai ở Cài đặt chấm công.</div>') +
    ccNhanHang('Bộ phận') + ccHang(hB) + '</div>';
}

var xepDang = 0;
async function xepBam(e) {
  var t, kq = xepKq || {};
  if ((t = e.target.closest('[data-xldiem]'))) { xepS.diem = t.getAttribute('data-xldiem'); go(scrXepLich, true); return; }
  if (e.target.closest('[data-xlbptc]')) { xepS.tat_ca = 1; xepS.bo_phan = ''; go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xlbp]'))) { xepS.tat_ca = 0; xepS.bo_phan = t.getAttribute('data-xlbp'); go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xltuan]'))) { xepS.tuan = ccCong(xepS.tuan, +t.getAttribute('data-xltuan')); xepS.ngay = ''; go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xlngay]'))) { xepS.ngay = t.getAttribute('data-xlngay'); xepVe(); return; }
  if (xepDang) return;
  if ((t = e.target.closest('[data-xlthem]'))) {
    var c = (kq.ca || []).filter(function (x) { return x.ma === t.getAttribute('data-xlthem'); })[0];
    if (!c) return;
    var muc = xepNguoiChoCa(kq, c, xepS.ngay);
    if (!muc.length) { toast(+kq.tat_ca ? 'Chưa có nhân viên nào thuộc bộ phận của ca này trên app.' : 'Bộ phận chưa có nhân viên nào trên app.', 3500); return; }
    sheet('Thêm người vào ' + c.ten + ' ' + ccDm(xepS.ngay), muc, '', async function (it) {
      if (it.mo) { toast(it.phu, 3500); return; }
      xepDang = 1;
      try { await api('vagabond.cham_cong.xep_them', { ngay_ca: xepS.ngay, ca: c.ma, nhan_vien: it.value, diem: xepS.diem }); go(scrXepLich, true); }
      catch (er) { toast(errMsg(er), 5000); }
      finally { xepDang = 0; }
    }, muc.length > 7);
    return;
  }
  var viec = null, ts = { tuan: xepS.tuan, diem: xepS.diem, bo_phan: xepS.bo_phan }, tc = !!xepS.tat_ca;
  /* v948: thao tác cả tuần kèm cờ Tất cả; máy chủ tự tính các bộ phận được phép ở điểm này. */
  var tsTuan = tc ? { tuan: xepS.tuan, diem: xepS.diem, bo_phan: '', tat_ca: 1 } : ts;
  if ((t = e.target.closest('[data-xlmau]'))) {
    if (t.getAttribute('data-xlmau') === 'xep') {
      sheet('Xếp tuần ' + ccDm(xepS.tuan) + ' theo mẫu', (kq.mau || []).map(function (m) { return { value: m.ma, label: m.ten, phu: m.so_ca + ' ca · lưu ngày ' + ccDm(m.ngay_luu) }; }), '', async function (it) {
        if (!await hoiCo('Xếp theo mẫu ' + it.label + '?', 'Các ca trong mẫu vào tuần ' + ccDm(xepS.tuan) + ' dạng nháp. Người đang nghỉ, đã có ca cùng giờ hoặc đã nghỉ việc thì bỏ qua. Xong bấm Gửi lịch cả tuần.', 'Xếp theo mẫu')) return;
        xepDang = 1;
        try {
          var r = await api('vagabond.cham_cong.xep_theo_mau', Object.assign({ mau: it.value }, ts));
          toast('Đã xếp ' + r.da + ' ca' + (r.bo ? ', bỏ qua ' + r.bo + ' ca' : '') + '.', 4000);
          await scrXepLich();
          if (r.bo && (r.ly_do || []).length) sheet('Bỏ qua ' + r.bo + ' ca', r.ly_do.map(function (c, i) { return { value: String(i), label: c }; }), '', function () { }, false);
        }
        catch (er) { toast(errMsg(er), 5000); }
        finally { xepDang = 0; }
      }, false);
    } else if (t.getAttribute('data-xlmau') === 'xoa') {
      sheet('Chọn mẫu cần xoá', (kq.mau || []).map(function (m) { return { value: m.ma, label: m.ten, phu: m.so_ca + ' ca · lưu ngày ' + ccDm(m.ngay_luu) }; }), '', async function (it) {
        if (!await hoiCo('Xoá mẫu ' + it.label + '?', 'Chỉ xoá mẫu. Lịch đã xếp theo mẫu này giữ nguyên.', 'Xoá mẫu', true)) return;
        xepDang = 1;
        try { await api('vagabond.cham_cong.xoa_mau_lich', { ma: it.value, diem: xepS.diem, bo_phan: xepS.bo_phan }); toast('Đã xoá mẫu ' + it.label + '.', 3000); go(scrXepLich, true); }
        catch (er) { toast(errMsg(er), 5000); }
        finally { xepDang = 0; }
      }, false);
    } else {
      var ten = await hoiChu('Lưu tuần này thành mẫu', 'Tên mẫu, ví dụ Tuần thường. Trùng tên mẫu cũ thì thay mẫu cũ.', '');
      if (!ten) return;
      xepDang = 1;
      try { var rl = await api('vagabond.cham_cong.luu_mau_lich', Object.assign({ ten: ten }, ts)); toast((+rl.thay ? 'Đã thay mẫu ' : 'Đã lưu mẫu ') + ten + ' (' + rl.so_ca + ' ca).', 3000); go(scrXepLich, true); }
      catch (er) { toast(errMsg(er), 5000); }
      finally { xepDang = 0; }
    }
    return;
  }
  if (e.target.closest('[data-xlxuat]')) { nsXuat('lich_tuan', ts); return; }
  if ((t = e.target.closest('[data-xlbo]'))) { viec = ['vagabond.cham_cong.xep_bo', { ma: t.getAttribute('data-xlbo') }]; }
  else if ((t = e.target.closest('[data-xlnhan]'))) { viec = ['vagabond.cham_cong.xep_nhan', { ma: t.getAttribute('data-xlnhan') }]; }
  else if (e.target.closest('[data-xlnhanhet]')) {
    if (!await hoiCo('Nhận hết đăng ký tuần này?', (tc ? 'Của tất cả bộ phận đang xem: ' + xepDemBp(kq, 'Đăng ký').chu + '. ' : '') + 'Các ca nhân viên đăng ký vào lịch dạng nháp. Trùng giờ hoặc đang nghỉ thì bỏ qua. Xong bấm Gửi lịch cả tuần.', 'Nhận hết')) return;
    viec = ['vagabond.cham_cong.xep_nhan_het', tsTuan];
  }
  else if (e.target.closest('[data-xlchep]')) {
    if (!await hoiCo('Chép lịch tuần trước?', 'Các ca tuần trước ' + (tc ? 'của tất cả bộ phận đang xem' : 'của bộ phận này') + ' được chép sang tuần ' + ccDm(xepS.tuan) + ' dạng nháp. Người đã nghỉ, đã có ca cùng giờ thì bỏ qua.', 'Chép lịch')) return;
    viec = ['vagabond.cham_cong.chep_tuan_truoc', tsTuan];
  } else if (e.target.closest('[data-xlgui]')) {
    var gd = xepDemBp(kq, 'Nháp');
    if (!await hoiCo(tc ? 'Gửi ' + gd.so + ' ca của tất cả bộ phận?' : 'Gửi lịch cả tuần?', (tc ? gd.chu + '. ' : '') + 'Nhân viên thấy ca trong Lịch làm việc ngay sau khi gửi.', 'Gửi lịch')) return;
    viec = ['vagabond.cham_cong.gui_lich', tsTuan];
  }
  if (!viec) return;
  xepDang = 1;
  try {
    var r = await api(viec[0], viec[1]);
    if (r && r.da != null) toast((viec[0].indexOf('nhan_het') > 0 ? 'Đã nhận ' : 'Đã chép ') + r.da + ' ca' + (r.bo ? ', bỏ qua ' + r.bo + ' ca' : '') + '.', 4000);
    if (r && r.so != null) toast('Đã gửi ' + r.so + ' ca.', 3000);
    go(scrXepLich, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { xepDang = 0; }
}

/* v720 (Codex #658 HRQA02): câu cuối màn Xếp lịch nói đúng tình trạng tuần đang xem (theo điểm, bộ phận đang lọc).
   Không lấy "không còn nháp" làm bằng chứng đã gửi: tuần trống hay chỉ có đăng ký chưa nhận thì nói rõ. THUẦN. */
function xepChanMan(dong) {
  var ds = dong || [], dem = function (f) { return ds.filter(f).length; };
  var nhap = dem(function (r) { return r.trang_thai === 'Nháp'; });
  var dk = dem(function (r) { return r.trang_thai === 'Đăng ký'; });
  var gui = dem(function (r) { return r.trang_thai !== 'Nháp' && r.trang_thai !== 'Đăng ký' && r.trang_thai !== 'Đã huỷ'; });
  var them = dk ? ' Còn ' + dk + ' đăng ký ca chưa nhận.' : '';
  if (nhap) return nhap + ' dòng đang là nháp, nhân viên chưa thấy. Bấm Gửi lịch cả tuần.' + them;
  if (dk) return 'Còn ' + dk + ' đăng ký ca chưa nhận vào lịch. Bấm Nhận hoặc Nhận hết, rồi Gửi lịch cả tuần.' + (gui ? ' Đã gửi ' + gui + ' ca.' : '');
  if (gui) return 'Lịch tuần này đã gửi hết: ' + gui + ' ca, nhân viên đã thấy.';
  return 'Tuần này chưa có ca nào trong lịch. Xếp ca từng ngày, Chép tuần trước hoặc Xếp theo mẫu.';
}
