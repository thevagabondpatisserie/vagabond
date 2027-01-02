/* ==================== v703 Xếp lịch (bản vẽ 2, màn 6) ====================

Chọn điểm làm và bộ phận, xếp theo từng ngày trong tuần, chấm đỏ dưới ngày còn ca thiếu
người. Mỗi ca một thẻ: người đã xếp (bỏ bằng dấu ×), + Thêm người mở ô tìm tên; ai đã được
duyệt nghỉ hoặc đã có ca cùng giờ thì hiện mờ kèm lý do. Chép tuần trước, Gửi lịch cả tuần:
chưa gửi là Nháp, nhân viên chưa thấy. Máy chủ kiểm phạm vi, trùng giờ (cham_cong.py). */

var xepS = { tuan: '', diem: '', bo_phan: '', ngay: '', tat_ca: 0, kieu: '', du: 0 };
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
/* THUẦN: người đó đã báo không làm được ngày này (v1234). Người phụ trách vẫn xếp tay được sau khi hỏi lại. */
function xepBan(kq, nv, ngay) { return ((kq.ban || {})[nv] || []).indexOf(ngay) >= 0; }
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
    var ban = !ly && xepBan(kq, n.nhan_vien, ngay);
    var phu = [ban ? 'Báo không làm được ngày này' : '', +kq.tat_ca ? xepTenBp(kq, n.bo_phan) : '', n.loai_nv || '', dem[n.ho_ten + '|' + n.bo_phan] > 1 ? n.nhan_vien : ''].filter(Boolean).join(' · ');
    return { value: n.nhan_vien, label: n.ho_ten + (ly ? ' (không thêm được)' : ban ? ' (báo bận)' : ''), phu: ly ? ly + (phu ? ' · ' + phu : '') : phu, mo: !!ly };
  });
}

/* THUẦN v948: đếm dòng theo bộ phận để hỏi lại trước khi gửi: "Phục vụ 5, Pha chế 3 và 2 bộ phận nữa". */
function xepDemBp(kq, tt) {
  var dem = {}, ds = (kq.dong || []).filter(function (r) { return r.trang_thai === tt; });
  ds.forEach(function (r) { dem[r.bo_phan] = (dem[r.bo_phan] || 0) + 1; });
  var ma = Object.keys(dem).sort(function (a, b) { return dem[b] - dem[a] || (xepTenBp(kq, a) < xepTenBp(kq, b) ? -1 : 1); });
  return { so: ds.length, chu: ma.slice(0, 4).map(function (b) { return xepTenBp(kq, b) + ' ' + dem[b]; }).join(', ') + (ma.length > 4 ? ' và ' + (ma.length - 4) + ' bộ phận nữa' : '') };
}

/* THUẦN: dòng tính là có người đứng ca: đã xếp, chưa huỷ, không phải người đã duyệt nghỉ (Codex #938). */
/* THUẦN (v1363): người này còn đăng ký ca khác cùng giờ. Nhiều ca thì một dòng đếm số, bấm mới mở (luật 17, Codex #1436). */
function xlTrungGon(ds) { return ds.length > 1 ? ds.length + ' ca khác cùng giờ' : ds[0]; }
function xlTrung(ds) {
  ds = ds || [];
  if (!ds.length) return '';
  var kieu = 'font-size:13px;font-weight:400;line-height:1.4;color:#93370d', dau = 'Cũng đăng ký ' + h(xlTrungGon(ds)) + '. Chọn một ca';
  return ds.length === 1 ? '<span data-xltrung="1" style="display:block;' + kieu + '">' + dau + '.</span>' :
    '<details data-xltrung="1" style="' + kieu + '"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer">' + dau + ' · Xem</summary>' + ds.map(function (x) { return '<div>' + h(x) + '</div>'; }).join('') + '</details>';
}
function xepDungCa(r) { return r.trang_thai !== 'Đã huỷ' && r.trang_thai !== 'Đăng ký' && !+r.nghi_ca; }
/* THUẦN: ngày trong tuần còn ca thiếu người (theo số người cần của ca). */
function xepThieu(kq, ngay) {
  /* #762: xem Tất cả thì ngày thiếu người khi có một bộ phận còn thiếu ở một ca, đếm như lúc chọn từng bộ phận. */
  if (+kq.tat_ca) return (kq.ca || []).some(function (c) {
    var chung = c._so_nguoi != null ? c._so_nguoi : +c.so_nguoi;
    return xepBpCuaCa(kq, c).some(function (b) {
      /* v976: bộ phận có số người riêng thì so với số riêng (máy chủ tính sẵn ở so_bp). */
      var can = (c.so_bp || {})[b] == null ? chung : +c.so_bp[b];
      return can && (kq.dong || []).filter(function (r) { return r.ngay === ngay && r.ca === c.ma && r.bo_phan === b && xepDungCa(r); }).length < can;
    });
  });
  return (kq.ca || []).some(function (c) {
    var co = (kq.dong || []).filter(function (r) { return r.ngay === ngay && r.ca === c.ma && xepDungCa(r); }).length;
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
    var lam = ng.filter(xepDungCa).length, du = +c.so_nguoi ? lam >= +c.so_nguoi : true;
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px">' +
      '<div style="flex:1;font-size:15px;font-weight:700">' + h(c.ten + ' ' + c.vao + ' - ' + c.ra) + '</div>' +
      (+c.so_nguoi ? ccChip((du ? 'Đủ ' : 'Thiếu ' + (c.so_nguoi - lam) + ' · ') + lam + '/' + c.so_nguoi, du ? 'g' : 'r') : '') + '</div>' +
      '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + ng.map(function (r) {
        return '<span style="display:inline-flex;align-items:center;gap:4px;min-height:44px;padding:0 4px 0 12px;border-radius:999px;background:' + (+r.nghi_ca ? '#f2f4f7' : r.trang_thai === 'Nháp' ? '#fffaeb' : '#eff8ff') + ';font-size:14px">' +
          h(r.ho_ten) + (+r.nghi_ca ? ' (đã duyệt nghỉ)' : r.trang_thai === 'Nháp' ? ' (nháp)' : '') + (!+r.nghi_ca && xepBan(kq, r.nhan_vien, r.ngay) ? ' (báo bận)' : '') + (+r.da_cham ? '' : '<button type="button" data-xlbo="' + h(r.ma) + '" aria-label="Bỏ ' + h(r.ho_ten) + '" style="border:0;background:none;min-width:44px;min-height:44px;font-size:18px;cursor:pointer">×</button>') + '</span>';
      }).join('') + '<button type="button" data-xlthem="' + h(c.ma) + '" style="min-height:44px;padding:0 14px;border-radius:999px;border:1px dashed #98a2b3;background:#fff;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">+ Thêm người</button></div>' +
      (dk.length ? '<div style="font-size:13px;font-weight:700;color:#b54708;margin-top:10px">ĐĂNG KÝ, CHƯA NHẬN</div>' + dk.map(function (r) {
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:48px;margin-top:4px;padding-left:12px;border-radius:12px;background:#fffaeb">' +
          '<span style="flex:1;min-width:0;font-size:14px;font-weight:700;padding:6px 0">' + h(r.ho_ten) + xlTrung(r.trung_dk) + '</span>' +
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
  /* v950: Cả tuần là bảng theo người (xtBang, cuối tệp), cùng bộ lọc và nút cả tuần với màn theo ngày. */
  var ca7 = s.kieu === 'tuan';
  var k = frame('Xếp lịch', xepLoc(kq) + tuan + tlhTheChay(kq) + tlhTheXep(kq) + (tatCa || ca7 ? '' : mau + nsNutXuat('data-xlxuat="1"', 'Xuất Excel lịch tuần')) + bangDk + (ca7 ? xtBang(xepKq, s.tuan) : ngay + the + (tatCa ? giuaTc : '')) + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px">' +
    h(xepChanMan(kq.dong)) + '</div><button type="button" class="btn gh" data-xlchep="1" style="margin:12px 0 0;width:100%;min-height:48px">Chép tuần trước</button><div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-xldx="1" style="flex:1;min-height:48px"' + (ccCong(s.tuan, 6) > kq.hom_nay ? '' : ' disabled') + '>Đề xuất lịch</button>' +
      '<button type="button" class="btn" data-xlgui="1" style="flex:1;min-height:48px"' + (nhap ? '' : ' disabled') + '>Gửi lịch cả tuần</button></div>'
  });
  k.onclick = xepBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = xepBam;
}

/* THUẦN: v953 thẻ ca đang nhường chưa có người nhận trong tuần đang xem; không có thì không hiện gì. */
function tlhTheXep(kq) {
  var ds = (kq.dong || []).filter(function (r) { return +r.nhuong; }), xong = (kq.dong || []).filter(function (r) { return r.nhuong_tu_ten; });
  return (ds.length ? '<div class="card" style="padding:12px 16px;background:#fffaeb;font-size:14px;line-height:1.5"><b>' + ds.length + ' ca đang nhường, chưa có người nhận</b>' + ds.slice(0, 5).map(function (r) {
    return '<div style="font-size:13px">' + h(r.ho_ten + ' · ' + ccDm(r.ngay) + ' ' + r.gio_vao + ' - ' + r.gio_ra) + '</div>'; }).join('') + (ds.length > 5 ? '<div style="font-size:13px">và ' + (ds.length - 5) + ' ca nữa</div>' : '') + '</div>' : '') +
    (xong.length ? '<details class="card" style="padding:0 16px"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:700;color:#175cd3;cursor:pointer">' + xong.length + ' ca nhân viên tự đổi với nhau</summary><div style="padding:0 0 12px;font-size:13px;line-height:1.6;color:#475467">' +
      xong.map(function (r) { return h(ccDm(r.ngay) + ' ' + r.gio_vao + ' - ' + r.gio_ra + ': ' + r.nhuong_tu_ten + ' nhường ' + r.ho_ten); }).join('<br>') + '</div></details>' : '');
}

function xepLoc(kq) {
  var s = xepS;
  var hD = (kq.ds_diem || []).map(function (d) { return ccNutChip('data-xldiem="' + h(d.ma) + '"', d.ten, null, s.diem === d.ma, '#0f2b46'); }).join('');
  /* #762: chip Tất cả đứng đầu hàng Bộ phận (khi được xếp từ hai bộ phận trở lên). */
  var hB = ((kq.ds_bo_phan || []).length > 1 ? ccNutChip('data-xlbptc="1"', 'Tất cả', null, !!s.tat_ca, '#4338ca') : '') +
    (kq.ds_bo_phan || []).map(function (b) { return ccNutChip('data-xlbp="' + h(b.ma) + '"', b.ten, null, !s.tat_ca && s.bo_phan === b.ma, '#4338ca'); }).join('');
  return '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([{ ten: 'Điểm làm', phai: 1, html: hD && ccHang(hD) }, { ten: 'Bộ phận', phai: 1, html: ccHang(hB) }]) +
    (hD ? '' : '<div style="font-size:13px;color:#b42318">Chưa khai điểm làm. Kế toán khai ở Cài đặt chấm công.</div>') +
    ccNhanHang('Cách xem') + ccHang(ccNutChip('data-xtkieu=""', 'Từng ngày', null, s.kieu !== 'tuan', '#0f2b46') + ccNutChip('data-xtkieu="tuan"', 'Cả tuần', null, s.kieu === 'tuan', '#0f2b46')) + '</div>';
}

var xepDang = 0;
async function xepBam(e) {
  var t, kq = xepKq || {};
  if (xtBam(e) || tlhBamChay(e)) return;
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
  if (e.target.closest('[data-xldx]')) { await xepDeXuat(kq, tsTuan, tc); return; }
  if (e.target.closest('[data-xlxuat]')) { nsXuat('lich_tuan', ts); return; }
  if ((t = e.target.closest('[data-xlbo]'))) { viec = ['vagabond.cham_cong.xep_bo', { ma: t.getAttribute('data-xlbo') }]; }
  else if ((t = e.target.closest('[data-xlnhan]'))) { viec = ['vagabond.cham_cong.xep_nhan', { ma: t.getAttribute('data-xlnhan') }]; }
  else if (e.target.closest('[data-xlnhanhet]')) {
    if (!await hoiCo('Nhận hết đăng ký tuần này?', (tc ? 'Của tất cả bộ phận đang xem: ' + xepDemBp(kq, 'Đăng ký').chu + '. ' : '') + 'Các ca nhân viên đăng ký vào lịch dạng nháp. Người đăng ký nhiều ca trùng giờ thì để lại cho bạn chọn. Đang nghỉ thì bỏ qua. Xong bấm Gửi lịch cả tuần.', 'Nhận hết')) return;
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
    if (r && r.da != null) toast((viec[0].indexOf('nhan_het') > 0 ? 'Đã nhận ' : 'Đã chép ') + r.da + ' ca' + (r.bo ? ', bỏ qua ' + r.bo + ' ca' : '') + '.' + (+r.chon ? ' Còn ' + r.chon + ' đăng ký trùng giờ, chọn từng ca rồi bấm Nhận.' : ''), +r.chon ? 6000 : 4000);
    if (r && r.so != null) toast('Đã gửi ' + r.so + ' ca.', 3000);
    go(scrXepLich, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { xepDang = 0; }
}

/* ---------- v1234 Đề xuất lịch (de_xuat_lich.py, anh Việt chọn 30/12/2026) ----------
   Soạn ca nháp cho cả tuần theo số người mỗi ca cần, ngày nghỉ và ngày bận nhân viên đã báo. Không gửi cho nhân viên. */
/* THUẦN: các dòng nói chỗ nào còn thiếu, ai chưa được xếp và vì sao. */
function xepDxDong(r, tc) {
  var ds = (r.thieu || []).map(function (x) { return { label: (+x.mod ? 'Quản lý ca (MOD) mở ca: ' : 'Thiếu ' + x.thieu + ': ') + x.ten_ca + ', ' + x.ten_ngay, phu: (tc ? x.bo_phan + ' · ' : '') + x.vi_sao }; });
  (r.sat || []).forEach(function (x) { ds.push({ label: x.ten + ' làm tối rồi sáng hôm sau: ' + x.ngay.join(', '), phu: 'Nghỉ dưới 12 giờ giữa hai ca. Đổi người nếu bạn đó cần nghỉ.' }); });
  if ((r.chua_bao || []).length) ds.push({ label: r.chua_bao.length + ' người bán thời gian chưa báo ngày làm được', phu: r.chua_bao.join(', ') + '. Hạn báo ở Đăng ký ca là tối Thứ Sáu tuần trước đó. Quá hạn thì xếp tay.' });
  if ((r.chua_xep || []).length) ds.push({ label: r.chua_xep.length + ' người chưa có ca nào ở điểm này trong 4 tuần qua', phu: r.chua_xep.join(', ') + '. Hệ thống không tự xếp; cần thì thêm tay.' });
  if ((r.chua_khai || []).length) ds.push({ label: 'Chưa đề xuất được cho ' + r.chua_khai.join(', '), phu: 'Bộ phận chưa khai số người mỗi ca cần, hoặc chưa có lịch nào ở điểm này trong 4 tuần qua.' });
  return ds.map(function (x, i) { return { value: String(i), label: x.label, phu: x.phu }; });
}
async function xepDeXuat(kq, ts, tc) {
  var ban = Object.keys(kq.ban || {}).length, man = xtMan();
  if (!await hoiCo('Đề xuất lịch tuần ' + ccDm(xepS.tuan) + '?', 'Hệ thống soạn ca nháp cho ' + (tc ? 'tất cả bộ phận đang xem' : 'bộ phận này') + ', nhân viên chưa thấy. Ca xếp tay và ca đã gửi giữ nguyên; ca đề xuất lần trước chưa ai sửa thì soạn lại.' + (ban ? ' ' + ban + ' người đã báo ngày bận.' : ''), 'Đề xuất lịch')) return;
  if (xepDang) return;
  xepDang = 1;
  try {
    var r = await api('vagabond.de_xuat_lich.de_xuat', ts), ds = xepDxDong(r, tc), so = (+r.da || 0) + (+r.nhan || 0);
    await xtDocLai(man);
    /* Có chỗ cần xem lại thì danh sách tự nói số ca; thêm dòng báo nổi là che mất chữ. */
    if (ds.length && xtMan() === man) sheet((so ? 'Đã soạn ' + so + ' ca nháp' : 'Không có ca nào để soạn thêm') + '. Cần xem lại', ds, '', function () { }, false);
    else toast(so ? 'Đã soạn ' + so + ' ca nháp' + (+r.nhan ? ', trong đó ' + r.nhan + ' ca nhân viên đăng ký' : '') + '. Xem lại rồi bấm Gửi lịch cả tuần.' : 'Không có ca nào để soạn thêm.', 4500);
  } catch (er) { toast(errMsg(er), 6000); }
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
  return 'Tuần này chưa có ca nào trong lịch. Bấm Đề xuất lịch để soạn nháp, hoặc xếp ca từng ngày.';
}

/* ==================== v950 Xếp lịch cả tuần trên một trang ====================

Anh Việt chọn 22/12/2026 (ảnh duyệt A và C): bảng cả tuần theo người, nhóm theo bộ phận; bấm một ngày mở
số người đang làm từng giờ. Dùng chung dữ liệu, bộ lọc và nút cả tuần với màn xếp theo ngày;
màn theo ngày và luồng nhân viên tự đăng ký giữ nguyên. Máy chủ kiểm phạm vi, trùng giờ (cham_cong.py). */

var XT_THU = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
var XT_MOC = [10, 15, 19];
var XT_CSS = '<style>' +
  '.xt-luoi{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;align-items:stretch}' +
  '.xt-hang{padding:8px 10px;border-top:1px solid #eaecf0}.xt-ten{display:flex;flex-direction:row;gap:8px;align-items:baseline;margin-bottom:4px;font-size:14px;min-width:0}' +
  '.xt-ten b{overflow-wrap:anywhere}.xt-ten span{font-size:13px;color:#93370d}.xt-ten i{font-style:normal;font-weight:700;margin-left:auto;white-space:nowrap}' +
  '.xt-o{display:flex;flex-direction:column;gap:3px;min-width:0}' +
  '.xt-o button,.xt-o div{flex:1;box-sizing:border-box;width:100%;min-width:0;min-height:44px;margin:0;padding:2px 0;border-radius:9px;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;font:inherit;font-size:13px;line-height:1.25;overflow:hidden}' +
  '.xt-o button{cursor:pointer}.xt-dai{display:none}.xt-dai,.xt-ngan{max-width:100%;overflow:hidden;text-overflow:ellipsis}.xt-dai{white-space:nowrap}' +
  '.xt-ngay{min-height:48px;min-width:0;border:0;background:none;padding:0;color:#175cd3;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;font:inherit}' +
  '.xt-gio{min-height:28px;display:flex;align-items:center;justify-content:center;border-radius:8px;font-size:14px;font-weight:700}' +
  '@media(min-width:900px){.xt-hang{display:grid;grid-template-columns:190px minmax(0,1fr) 76px;gap:8px;align-items:center;padding:4px 12px}.xt-ten{display:contents}' +
  '.xt-ten b{grid-column:1;grid-row:1}.xt-ten span{grid-column:1;grid-row:2}.xt-ten i{grid-column:3;grid-row:1/3;margin:0;text-align:center}.xt-ten b:only-of-type:not(:has(+span)){grid-row:1/3}.xt-hang>.xt-luoi{grid-column:2;grid-row:1/3}.xt-dai{display:block}.xt-ngan{display:none}}' +
  '</style>';

/* THUẦN: dòng tính vào số người đang làm và giờ tuần: đã xếp (nháp, đã gửi), không tính đăng ký chưa nhận, ca đã duyệt nghỉ.
   Ca phát sinh không tính vì không có giờ ra dự kiến. */
function xtTinh(r) { return !+r.phat_sinh && xepDungCa(r) && !!r.gio_vao && !!r.gio_ra; }
/* THUẦN: phút bắt đầu, kết thúc; ca qua nửa đêm thì kết thúc cộng một ngày. */
function xtKhung(r) { var a = ccPhut(r.gio_vao), b = ccPhut(r.gio_ra); return [a, b <= a ? b + 1440 : b]; }
/* THUẦN: số người khác nhau đang làm lúc gio (0 tới 23) ngày đó, kể cả ca qua đêm của ngày trước. */
function xtSoNguoi(kq, ngay, gio) {
  var truoc = ccCong(ngay, -1), p = gio * 60, da = {};
  (kq.dong || []).concat(kq.dong_truoc || []).forEach(function (r) {
    if (!xtTinh(r) || (r.ngay !== ngay && r.ngay !== truoc)) return;
    var k = xtKhung(r), m = r.ngay === ngay ? p : p + 1440;
    if (k[0] <= m && m < k[1]) da[r.nhan_vien] = 1;
  });
  return Object.keys(da).length;
}
/* THUẦN: số giờ đã xếp trong tuần của một người, trừ nghỉ giữa ca, kể cả ca ở điểm khác. */
function xtGioTuan(kq, nv) {
  var p = (kq.dong || []).concat(kq.dong_khac || []).reduce(function (t, r) {
    if (r.nhan_vien !== nv || !xtTinh(r)) return t;
    var k = xtKhung(r); return t + Math.max(0, k[1] - k[0] - (+r.nghi_giua || 0));
  }, 0);
  return String(Math.round(p / 6) / 10).replace('.', ',');
}
/* THUẦN: số người cần ở một mốc giờ; null là chưa khai. Chỉ so khi xem đủ mọi bộ phận. */
function xtCan(kq, gio) {
  var v = +kq.tat_ca ? (kq.can_gio || {})[gio] : null;
  return v == null || v === '' ? null : +v;
}
/* THUẦN: người trong bảng, nhóm theo bộ phận. Người còn dòng lịch mà không còn trong danh sách (đổi bộ phận,
   nghỉ việc) vẫn hiện theo dòng lịch, để không mất dấu ca nào. */
function xtNhom(kq, du) {
  var co = {}, da = {}, ds = [], an = 0;
  (kq.dong || []).forEach(function (r) { co[r.nhan_vien] = r; });
  (kq.nhan_vien || []).concat((kq.dong || []).map(function (r) { return { nhan_vien: r.nhan_vien, ho_ten: r.ho_ten, bo_phan: r.bo_phan, loai_nv: '', la: 1 }; })).forEach(function (n) {
    if (da[n.nhan_vien]) return;
    da[n.nhan_vien] = 1;
    if (!du && !co[n.nhan_vien]) { an++; return; }
    ds.push(n);
  });
  var thuTu = (kq.ds_bo_phan || []).map(function (b) { return b.ma; });
  ds.forEach(function (n) { if (thuTu.indexOf(n.bo_phan) < 0) thuTu.push(n.bo_phan); });
  return { an: an, nhom: thuTu.map(function (b) { return { ma: b, ten: xepTenBp(kq, b), nguoi: ds.filter(function (n) { return n.bo_phan === b; }) }; }).filter(function (g) { return g.nguoi.length; }) };
}
function xtNguoi(kq, nv) {
  var n = (kq.nhan_vien || []).filter(function (x) { return x.nhan_vien === nv; })[0];
  if (n) return n;
  var r = (kq.dong || []).filter(function (x) { return x.nhan_vien === nv; })[0] || {};
  return { nhan_vien: nv, ho_ten: r.ho_ten || '', bo_phan: r.bo_phan || '' };
}
/* THUẦN: tên ca gọn: bỏ phần giờ ghi trong ngoặc vì giờ đã hiện riêng. */
function xtTenCa(kq, r) {
  if (+r.phat_sinh) return 'Phát sinh';
  var c = (kq.ca || []).filter(function (x) { return x.ma === r.ca; })[0];
  return (String((c && c.ten) || r.ten_ca || 'Ca').replace(/\s*\([^)]*\)\s*/g, ' ').trim()) || 'Ca';
}
function xtMau(r) {
  if (r.trang_thai === 'Nháp') return 'background:#fffaeb;border:1px solid #fdb022;color:#7a2e0e';
  if (r.trang_thai === 'Đăng ký') return 'background:#fff;border:2px dashed #dc6803;color:#93370d';
  return ccPhut(r.gio_vao) >= 720 ? 'background:#eef4ff;border:1px solid #c7d7fe;color:#2d3282' : 'background:#ecfdf3;border:1px solid #abefc6;color:#05603a';
}
function xtChuTt(r) { return r.trang_thai === 'Đăng ký' ? 'đăng ký, chờ nhận' : String(r.trang_thai || '').toLowerCase(); }
/* THUẦN: cấm tạo ca chồng lên chính dòng đang đổi: bỏ dòng đó ra rồi mới kiểm trùng giờ. */
function xtBo(kq, ma) { return Object.assign({}, kq, { dong: (kq.dong || []).filter(function (r) { return r.ma !== ma; }) }); }
/* THUẦN: các ca một người nhận được trong ngày, kèm lý do ca nào không được. */
function xtCaCho(kq, nv, ngay) {
  var bp = xtNguoi(kq, nv).bo_phan;
  return (kq.ca || []).filter(function (c) { return !(c.bo_phan || []).length || c.bo_phan.indexOf(bp) >= 0; }).map(function (c) {
    var ly = xepLyDo(kq, nv, ngay, c), g = c.vao + ' - ' + c.ra;
    return { value: c.ma, label: xtTenCa(kq, { ca: c.ma }) + ' ' + g + (ly ? ' (không thêm được)' : ''), phu: ly, mo: !!ly };
  });
}

function xtSoGio(so, can, nhan) {
  var thieu = can != null && so < can;
  return '<div class="xt-gio" aria-label="' + h(nhan + ': ' + so + ' người' + (can != null ? ', cần ' + can : '')) + '" style="background:' + (can == null ? '#f2f4f7;color:#101828' : (thieu ? '#fee4e2;color:#b42318' : '#ecfdf3;color:#05603a')) + '">' + so + '</div>';
}
function xtO(kq, n, ngay) {
  var ten = h(n.ho_ten), dm = ccDm(ngay);
  var o = (kq.dong || []).filter(function (r) { return r.nhan_vien === n.nhan_vien && r.ngay === ngay; }).map(function (r) {
    return '<button type="button" data-xtca="' + h(r.ma) + '" aria-label="' + ten + ' ' + dm + ', ' + h(xtTenCa(kq, r) + ' ' + r.gio_vao + ' - ' + r.gio_ra + ', ' + xtChuTt(r)) + '" style="' + xtMau(r) + '">' +
      '<b class="xt-dai">' + h(xtTenCa(kq, r)) + '</b>' + (+r.phat_sinh ? '<span class="xt-dai">vào ' + h(r.gio_vao) + '</span><span class="xt-ngan">vào<br>' + h(r.gio_vao) + '</span>' :
        '<span class="xt-dai">' + h(r.gio_vao + '-' + r.gio_ra) + '</span><span class="xt-ngan">' + h(r.gio_vao) + '<br>' + h(r.gio_ra) + '</span>') + '</button>';
  }).join('');
  o += (kq.dong_khac || []).filter(function (r) { return r.nhan_vien === n.nhan_vien && r.ngay === ngay; }).map(function (r) {
    return '<div style="background:#f2f4f7;border:1px solid #e4e7ec;color:#475467"><b class="xt-dai">' + h(r.ten_diem || 'Điểm khác') + '</b><span class="xt-dai">' + h(r.gio_vao + '-' + r.gio_ra) + '</span><span class="xt-ngan">Nơi<br>khác</span></div>';
  }).join('');
  if (((kq.nghi || {})[n.nhan_vien] || []).indexOf(ngay) >= 0 || (kq.dong || []).some(function (r) { return +r.nghi_ca && r.nhan_vien === n.nhan_vien && r.ngay === ngay; })) o += '<div style="background:#f2f4f7;border:1px solid #e4e7ec;color:#475467;font-weight:700">Nghỉ</div>';
  var ban = xepBan(kq, n.nhan_vien, ngay);
  if (o && ban) o += '<div style="background:#fef3f2;border:1px solid #fecdca;color:#b42318;font-weight:700">Bận</div>';
  if (!o) o = n.la ? '<div></div>' : '<button type="button" data-xttrong="' + h(n.nhan_vien) + '|' + ngay + '" aria-label="Thêm ca cho ' + ten + ' ' + dm + (ban ? ', đã báo bận' : '') + '" style="' + (ban ? 'background:#fef3f2;border:1px solid #fecdca;color:#b42318;font-size:13px;font-weight:700">Bận' : 'background:#fff;border:1px dashed #d0d5dd;color:#667085;font-size:18px">+') + '</button>';
  return '<div class="xt-o">' + o + '</div>';
}
function xtNutAn(an) {
  return an || xepS.du ? '<button type="button" data-xtdu="1" style="width:100%;min-height:48px;border:0;border-top:1px solid #eaecf0;background:none;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">' +
    (xepS.du ? 'Ẩn người chưa có ca' : 'Hiện thêm ' + an + ' người chưa có ca tuần này') + '</button>' : '';
}
function xtChuThich(kq) {
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px 14px;font-size:13px;color:#475467;padding:10px 14px;border-top:1px solid #eaecf0">' +
    [['Đã gửi, ca sáng', '#ecfdf3', '1px solid #abefc6'], ['Đã gửi, ca chiều tối', '#eef4ff', '1px solid #c7d7fe'], ['Nháp', '#fffaeb', '1px solid #fdb022'], ['Đăng ký, chờ nhận', '#fff', '2px dashed #dc6803'], ['Nghỉ, làm nơi khác', '#f2f4f7', '1px solid #e4e7ec'], ['Báo bận', '#fef3f2', '1px solid #fecdca']].map(function (x) {
      return '<span style="display:inline-flex;align-items:center;gap:6px"><i style="box-sizing:border-box;width:16px;height:16px;border-radius:5px;background:' + x[1] + ';border:' + x[2] + '"></i>' + x[0] + '</span>';
    }).join('') + (kq.du_gio === 0 ? '<span style="flex-basis:100%">Giờ tuần chỉ tính ca ở điểm bạn phụ trách.</span>' : '') + '</div>';
}

/* Bảng cả tuần, đặt trong màn Xếp lịch khi chọn Cả tuần. */
function xtBang(kq, tuan) {
  var ngay = XT_THU.map(function (t, i) { return ccCong(tuan, i); }), g = xtNhom(kq, xepS.du);
  var html = '<div class="card" style="padding:0;overflow:hidden">' + XT_CSS +
    '<div class="xt-hang" style="border-top:0"><div class="xt-ten"><b>Bấm một ngày để xem từng giờ</b><i>Giờ tuần</i></div><div class="xt-luoi">' + ngay.map(function (d, i) {
      return '<button type="button" class="xt-ngay" data-xtngay="' + d + '" aria-label="Xem từng giờ ' + XT_THU[i] + ' ' + ccDm(d) + '"><span style="font-size:13px">' + XT_THU[i] + '</span><b style="font-size:16px">' + d.slice(8) + '</b></button>';
    }).join('') + '</div></div>' +
    XT_MOC.map(function (m) {
      var can = xtCan(kq, m);
      return '<div class="xt-hang" style="background:#f9fafb;padding-top:3px;padding-bottom:3px"><div class="xt-ten" style="margin-bottom:2px"><b style="font-size:13px">Số người lúc ' + m + 'h' + (can != null ? ' (cần ' + can + ')' : '') + '</b></div><div class="xt-luoi">' +
        ngay.map(function (d) { return xtSoGio(xtSoNguoi(kq, d, m), can, ccDm(d) + ' lúc ' + m + 'h'); }).join('') + '</div></div>';
    }).join('') +
    g.nhom.map(function (b) {
      return '<div style="padding:10px 12px 4px;border-top:1px solid #eaecf0;font-size:13px;font-weight:700;color:#175cd3">' + h(b.ten) + '</div>' + b.nguoi.map(function (n) {
        return '<div class="xt-hang"><div class="xt-ten"><b>' + h(n.ho_ten) + '</b>' + (n.loai_nv && n.loai_nv !== 'Toàn thời gian' ? '<span>' + h(n.loai_nv) + '</span>' : '') + '<i>' + xtGioTuan(kq, n.nhan_vien) + ' giờ</i></div><div class="xt-luoi">' +
          ngay.map(function (d) { return xtO(kq, n, d); }).join('') + '</div></div>';
      }).join('');
    }).join('') +
    (g.nhom.length ? '' : '<div class="emp"><div>Tuần này chưa ai có ca. Bấm Đề xuất lịch, hoặc Hiện thêm người để xếp tay.</div></div>') + xtNutAn(g.an) + xtChuThich(kq) + '</div>';
  return html;
}

/* ---------- từng giờ trong một ngày ---------- */
/* THUẦN: các ca có mặt trong một ngày: ca bắt đầu ngày đó, và phần sau nửa đêm của ca đêm hôm trước (tu_truoc). */
function xtDongNgay(kq, d) {
  var truoc = ccCong(d, -1);
  return (kq.dong || []).concat(kq.dong_truoc || []).filter(function (r) { return r.ngay === d || (r.ngay === truoc && !+r.phat_sinh && !!r.gio_vao && !!r.gio_ra && xtKhung(r)[1] > 1440); })
    .map(function (r) { return r.ngay === d ? r : Object.assign({}, r, { tu_truoc: 1 }); });
}
/* THUẦN: khung phút của ca tính theo ngày đang xem; ca từ hôm trước thì lùi một ngày. */
function xtKhungNgay(r) { var k = xtKhung(r), l = r.tu_truoc ? 1440 : 0; return [k[0] - l, k[1] - l]; }
/* THUẦN: khoảng giờ vẽ: phủ mọi ca trong ngày, ít nhất 7h tới 22h, trong 0h tới 24h. */
function xtKhoang(ds) {
  var a = 7, b = 22;
  ds.forEach(function (r) { if (!r.gio_vao || !r.gio_ra || +r.phat_sinh) return; var k = xtKhungNgay(r); a = Math.max(0, Math.min(a, Math.floor(k[0] / 60))); b = Math.max(b, Math.min(24, Math.ceil(k[1] / 60))); });
  return [a, b];
}
function scrXepNgay() {
  var kq = xepKq, d = xepS.ngay;
  if (!kq) return go(scrXepLich, true);
  var ds = xtDongNgay(kq, d), kh = xtKhoang(ds), a = kh[0], b = kh[1], gio = [];
  for (var i = a; i < b; i++) gio.push(i);
  var theo = {}, nguoi = [];
  ds.forEach(function (r) { if (!theo[r.nhan_vien]) { theo[r.nhan_vien] = []; nguoi.push(r.nhan_vien); } theo[r.nhan_vien].push(r); });
  var nhom = xtNhom({ ds_bo_phan: kq.ds_bo_phan, nhan_vien: nguoi.map(function (nv) { return xtNguoi(kq, nv); }), dong: ds }, 1).nhom;
  var chip = '<div class="card" style="padding:10px 12px"><div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px">' + XT_THU.map(function (t, j) {
    var x = ccCong(xepS.tuan, j), chon = x === d;
    return '<button type="button" data-xtdoi="' + x + '" aria-pressed="' + chon + '" aria-label="' + t + ' ' + ccDm(x) + '" style="min-width:0;min-height:52px;padding:0;border-radius:12px;border:1px solid #e4e7ec;background:' + (chon ? '#0f2b46' : '#fff') + ';color:' + (chon ? '#fff' : '#101828') + ';display:flex;flex-direction:column;align-items:center;justify-content:center;cursor:pointer"><span style="font-size:13px">' + t + '</span><b style="font-size:16px">' + x.slice(8) + '</b></button>';
  }).join('') + '</div></div>';
  var dem = XT_CSS + '<div class="card" style="padding:12px"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Số người đang làm từng giờ</div><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:4px">' + gio.map(function (g) {
    return '<div style="text-align:center"><div style="font-size:13px;color:#475467">' + g + 'h</div>' + xtSoGio(xtSoNguoi(kq, d, g), xtCan(kq, g), 'Lúc ' + g + 'h') + '</div>';
  }).join('') + '</div></div>';
  var w = (b - a) * 60;
  var bang = nhom.length ? '<div class="card" style="padding:0 12px 10px">' + nhom.map(function (x) {
    return '<div style="font-size:13px;font-weight:700;color:#175cd3;padding:10px 0 2px">' + h(x.ten) + '</div>' + x.nguoi.map(function (n) {
      return '<div style="border-top:1px solid #f2f4f7;padding:7px 0"><div style="font-size:14px;font-weight:700;margin-bottom:3px">' + h(n.ho_ten) + (n.loai_nv && n.loai_nv !== 'Toàn thời gian' ? ' <span style="font-size:13px;font-weight:500;color:#93370d">' + h(n.loai_nv) + '</span>' : '') + '</div>' +
        theo[n.nhan_vien].map(function (r) {
          var k = xtKhungNgay(r), t = +r.phat_sinh ? 0 : Math.max(0, k[0] - a * 60) / w * 100, p = +r.phat_sinh ? 100 : Math.max(4, (Math.min(b * 60, k[1]) - Math.max(a * 60, k[0])) / w * 100);
          var gc = +r.phat_sinh ? 'vào ' + r.gio_vao : r.gio_vao + '-' + r.gio_ra + (r.tu_truoc ? ' từ hôm trước' : '') + (+r.nghi_ca ? ' đã duyệt nghỉ' : '');
          /* Nút phủ cả dòng để vùng bấm luôn đủ lớn; thanh màu chỉ là hình, chữ giờ không bị cắt ở ca ngắn. */
          return '<button type="button" data-xtca="' + h(r.ma) + '" aria-label="' + h(n.ho_ten + ', ' + xtTenCa(kq, r) + ' ' + gc + ', ' + xtChuTt(r)) + '" style="display:block;position:relative;width:100%;min-height:44px;margin:0 0 3px;padding:0;border:0;border-radius:9px;background:#f9fafb;color:#101828;cursor:pointer;text-align:left">' +
            '<span style="position:absolute;box-sizing:border-box;bottom:4px;height:12px;left:' + t + '%;width:' + p + '%;border-radius:6px;' + xtMau(r).replace(/background:#[0-9a-f]+/, 'background:' + (r.trang_thai === 'Đăng ký' ? '#fff' : r.trang_thai === 'Nháp' ? '#fdb022' : ccPhut(r.gio_vao) >= 720 ? '#6172f3' : '#17b26a')) + '"></span>' +
            '<span style="display:block;padding:3px 8px 20px;font-size:13px;font-weight:700">' + h(xtTenCa(kq, r) + ' ' + gc) + (r.trang_thai === 'Đã gửi' ? '' : ' <span style="font-weight:500">(' + h(xtChuTt(r)) + ')</span>') + '</span></button>';
        }).join('') + '</div>';
    }).join('');
  }).join('') + '</div>' : '<div class="emp"><div class="e1">🗓️</div><div>Ngày này chưa ai có ca. Bấm Thêm người.</div></div>';
  var k = frame('Từng giờ ' + ccDm(d), chip + dem + bang + '<div style="height:20px"></div>', { taiLai: function () { return xtDocLai(xtMan()); }, footer: '<button type="button" class="btn" data-xtthem="1" style="min-height:48px">+ Thêm người vào ngày này</button>' });
  k.onclick = xepBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = xepBam;
}

/* ---------- thao tác trên một ô ---------- */
/* Đọc lại rồi vẽ tại chỗ, giữ chỗ đang cuộn: bảng dài, xếp một ô không bị kéo về đầu trang. */
function xtMan() { return S.stack && S.stack[S.stack.length - 1]; }
/* man: màn lúc bấm. Đã sang màn khác trong lúc ghi hay đọc thì không vẽ đè lên màn đó (Codex #933). */
async function xtDocLai(man) {
  if (xtMan() !== man) return;
  var luot = ++xepLuot, o = document.getElementById('vgbBody'), y = o ? o.scrollTop : 0;
  var kq = await api('vagabond.cham_cong.xep_lich_xem', { tuan: xepS.tuan, diem: xepS.diem, bo_phan: xepS.tat_ca ? '' : xepS.bo_phan, tat_ca: xepS.tat_ca ? 1 : 0 });
  if (luot !== xepLuot || xtMan() !== man) return;
  xepKq = kq;
  if (man === scrXepNgay) scrXepNgay(); else xepVe();
  o = document.getElementById('vgbBody'); if (o) o.scrollTop = y;
}
async function xtLam(ham, ts, xong) {
  if (xepDang) return;
  xepDang = 1;
  var man = xtMan();
  try { await api('vagabond.cham_cong.' + ham, ts); toast(xong, 3500); await xtDocLai(man); }
  catch (er) { toast(errMsg(er), 5000); }
  finally { xepDang = 0; }
}
function xtThemCa(nv, ngay) {
  var kq = xepKq, n = xtNguoi(kq, nv), ds = xtCaCho(kq, nv, ngay);
  if (!ds.length) { toast('Chưa có ca nào cho bộ phận của người này. Kế toán khai ca ở Cài đặt chấm công.', 4500); return; }
  sheet('Xếp ca cho ' + n.ho_ten + ' ' + ccDm(ngay), ds, '', function (it) {
    if (it.mo) { toast(it.phu, 3500); return; }
    xtLam('xep_them', { ngay_ca: ngay, ca: it.value, nhan_vien: nv, diem: xepS.diem }, 'Đã xếp, ca đang là nháp.');
  }, ds.length > 7 ? 'tim' : false);
}
function xtMoCa(ma) {
  var kq = xepKq, r = (kq.dong || []).filter(function (x) { return x.ma === ma; })[0];
  if (!r) { if ((kq.dong_truoc || []).some(function (x) { return x.ma === ma; })) toast('Ca đêm Chủ Nhật tuần trước. Mở tuần trước để sửa.', 4000); return; }
  if (+r.phat_sinh) { toast('Ca phát sinh do nhân viên tự chấm. Xem ở Bảng chấm công.', 4000); return; }
  if (+r.da_cham) { toast('Ca này đã có giờ chấm. Sửa giờ ở Bảng chấm công.', 4000); return; }
  var dk = r.trang_thai === 'Đăng ký', gui = !dk && r.trang_thai !== 'Nháp', nhac = gui ? 'Ca mới là nháp, cần bấm Gửi lịch cả tuần' : '';
  var ds = dk ? [{ value: 'nhan', label: 'Nhận vào lịch', phu: (r.trung_dk || []).length ? 'Cũng đăng ký ' + xlTrungGon(r.trung_dk) + '. Nhận ca này thì ca kia hết chờ.' : 'Thành ca nháp, gửi cùng lịch cả tuần', icon: '✅' }, { value: 'bo', label: 'Bỏ đăng ký', phu: 'Nhân viên không làm ca này', icon: '✖️' }] :
    [{ value: 'ca', label: 'Đổi sang ca khác', phu: nhac, icon: '🕒' }, { value: 'nguoi', label: 'Chuyển cho người khác', phu: nhac, icon: '🔁' },
      { value: 'them', label: 'Xếp thêm ca trong ngày', phu: 'Khi người này làm hai ca', icon: '➕' }, { value: 'bo', label: 'Bỏ khỏi lịch', phu: '', icon: '✖️' }];
  sheet(r.ho_ten + ' ' + ccDm(r.ngay) + ', ' + r.gio_vao + ' - ' + r.gio_ra, ds, '', async function (it) {
    if (it.value === 'nhan') return xtLam('xep_nhan', { ma: ma }, 'Đã nhận, ca đang là nháp.');
    if (it.value === 'them') return xtThemCa(r.nhan_vien, r.ngay);
    if (it.value === 'bo') {
      if (!await hoiCo(dk ? 'Bỏ đăng ký này?' : 'Bỏ ca của ' + r.ho_ten + '?', gui ? 'Ca đã gửi cho nhân viên sẽ bị huỷ khỏi Lịch làm việc.' : 'Ca này sẽ không còn trong lịch.', 'Bỏ ca', true)) return;
      return xtLam('xep_bo', { ma: ma }, 'Đã bỏ khỏi lịch.');
    }
    var k2 = xtBo(kq, ma), chon, td;
    if (it.value === 'ca') { td = 'Đổi ca cho ' + r.ho_ten; chon = xtCaCho(k2, r.nhan_vien, r.ngay).filter(function (x) { return x.value !== r.ca; }); }
    else {
      var c = (kq.ca || []).filter(function (x) { return x.ma === r.ca; })[0];
      if (!c) { toast('Ca này không còn dùng ở điểm đang xem. Đổi sang ca khác trước.', 4000); return; }
      td = 'Chuyển ca ' + r.gio_vao + ' - ' + r.gio_ra + ' cho'; chon = xepNguoiChoCa(k2, c, r.ngay).filter(function (x) { return x.value !== r.nhan_vien; });
    }
    if (!chon.length) { toast(it.value === 'ca' ? 'Không có ca nào khác cho người này.' : 'Không có người nào khác nhận được ca này.', 4000); return; }
    sheet(td, chon, '', function (x) {
      if (x.mo) { toast(x.phu, 3500); return; }
      xtLam('xep_doi', it.value === 'ca' ? { ma: ma, ca: x.value } : { ma: ma, nhan_vien: x.value }, 'Đã đổi, ca mới đang là nháp.');
    }, chon.length > 7 ? 'tim' : false);
  }, false);
}
/* Nhận cú bấm của bảng tuần và màn từng giờ; trả true là đã xử lý. xepBam gọi trước mọi nhánh khác. */
function xtBam(e) {
  var t;
  if ((t = e.target.closest('[data-xtkieu]'))) { xepS.kieu = t.getAttribute('data-xtkieu'); xepVe(); return true; }
  if (e.target.closest('[data-xtdu]')) { xepS.du = xepS.du ? 0 : 1; xepVe(); return true; }
  if ((t = e.target.closest('[data-xtngay]'))) { xepS.ngay = t.getAttribute('data-xtngay'); go(scrXepNgay); return true; }
  if ((t = e.target.closest('[data-xtdoi]'))) { xepS.ngay = t.getAttribute('data-xtdoi'); scrXepNgay(); return true; }
  if ((t = e.target.closest('[data-xtca]'))) { if (!xepDang) xtMoCa(t.getAttribute('data-xtca')); return true; }
  if ((t = e.target.closest('[data-xttrong]'))) { if (!xepDang) { var p = t.getAttribute('data-xttrong').split('|'), d = p.pop(); xtThemCa(p.join('|'), d); } return true; }
  if (e.target.closest('[data-xtthem]')) {
    if (xepDang) return true;
    var kq = xepKq, ds = (kq.nhan_vien || []).map(function (n) {
      var nghi = ((kq.nghi || {})[n.nhan_vien] || []).indexOf(xepS.ngay) >= 0;
      return { value: n.nhan_vien, label: n.ho_ten + (nghi ? ' (không thêm được)' : ''), phu: nghi ? 'Đã duyệt nghỉ ngày này' : [xepTenBp(kq, n.bo_phan), n.loai_nv || '', 'đã xếp ' + xtGioTuan(kq, n.nhan_vien) + ' giờ tuần này'].filter(Boolean).join(' · '), mo: nghi };
    });
    if (!ds.length) { toast('Bộ phận chưa có nhân viên nào trên app.', 3500); return true; }
    sheet('Thêm người ' + ccDm(xepS.ngay), ds, '', function (it) { if (it.mo) { toast(it.phu, 3500); return; } xtThemCa(it.value, xepS.ngay); }, ds.length > 7 ? 'tim' : false);
    return true;
  }
  return false;
}

/* ==================== v955 Chỗ còn thiếu sau khi gửi lịch (lich_tu_chay.py) ==================== */
var TLH_GON = 'padding:0 16px;min-height:48px;display:flex;align-items:center;font-size:14px;font-weight:700;color:#175cd3;cursor:pointer';
function tlhNut(thuoc, chu, chinh) {
  return '<button type="button" ' + thuoc + ' style="flex:none;min-height:44px;padding:0 16px;border-radius:999px;border:' + (chinh ? '0' : '1px solid #98a2b3') + ';background:' + (chinh ? '#0d9488' : '#fff') + ';color:' + (chinh ? '#fff' : '#175cd3') + ';font-size:14px;font-weight:700;cursor:pointer">' + chu + '</button>';
}
/* THUẦN: tuần đã gửi hết mà còn ca thiếu người: hiện để bấm Chọn người, xếp vào là gửi luôn cho người đó. */
function tlhTheChay(kq) {
  var html = ((kq || {}).thieu_sau || []).map(function (x, i) {
    return '<div class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:10px;background:#fef3f2"><div style="flex:1;min-width:0;font-size:14px;line-height:1.45"><b>Tuần sau còn ' + x.so + ' chỗ chưa ai nhận</b><br>' + h(x.ten + tlhTenDiem(kq, x.diem)) + '</div>' + tlhNut('data-tlsau="' + i + '"', 'Xem') + '</div>';
  });
  var gon = html.slice(0, 2).join('') + (html.length > 2 ? '<details><summary class="card" style="' + TLH_GON + '">Còn ' + (html.length - 2) + ' nơi thiếu người · Xem thêm</summary>' + html.slice(2).join('') + '</details>' : '');
  return gon + ((kq || {}).con_thieu || []).map(function (x, i) {
    var so = x.thieu.reduce(function (t, y) { return t + y.thieu; }, 0), dong = x.thieu.map(function (y, j) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #fee4e2"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(y.ten_ca + ', ' + y.ten_ngay) + '</div>' +
        '<div style="font-size:13px;color:#475467">' + h(y.gio_vao + ' - ' + y.gio_ra + ', thiếu ' + y.thieu + ' người') + '</div></div>' + tlhNut('data-tlcho="' + i + '|' + j + '" aria-label="Chọn người cho ' + h(y.ten_ca + ' ' + y.ten_ngay) + '"', 'Chọn người', 1) + '</div>';
    });
    return (dong.length ? '<div class="card" style="padding:12px 16px;background:#fef3f2"><div style="font-size:14px;font-weight:700;color:#b42318;margin-bottom:6px">' + h(x.ten) + ': còn ' + so + ' chỗ chưa ai nhận</div>' + dong.slice(0, 2).join('') +
        (dong.length > 2 ? '<details><summary style="' + TLH_GON.replace('0 16px', '0') + '">Còn ' + (dong.length - 2) + ' ca thiếu người · Xem thêm</summary>' + dong.slice(2).join('') + '</details>' : '') + '</div>' : '');
  }).join('');
}
function tlhTenDiem(kq, ma) { var d = (kq.ds_diem || []).filter(function (x) { return x.ma === ma; })[0]; return d ? ' · ' + d.ten : ''; }
/* Bấm trong khối chỗ còn thiếu; trả true là đã xử lý. */
function tlhBamChay(e) {
  var t, kq = xepKq || {};
  if ((t = e.target.closest('[data-tlsau]'))) {
    var x = kq.thieu_sau[+t.getAttribute('data-tlsau')];
    xepS.tuan = ccCong(xepS.tuan, 7); xepS.ngay = ''; xepS.tat_ca = 0; xepS.bo_phan = x.bo_phan; if (x.diem) xepS.diem = x.diem;
    go(scrXepLich, true); return true;
  }
  if ((t = e.target.closest('[data-tlcho]'))) { var p = t.getAttribute('data-tlcho').split('|'), b = kq.con_thieu[+p[0]]; tlhChonNguoi(b.bo_phan, b.thieu[+p[1]]); return true; }
  return false;
}
async function tlhChonNguoi(bp, c) {
  if (xepDang) return;
  xepDang = 1;
  var man = xtMan(), ts = { bo_phan: bp, ngay_ca: c.ngay, ca: c.ca, diem: c.diem }, ds;
  try { ds = await api('vagabond.lich_tu_chay.nguoi_cho', ts); }
  catch (er) { toast(errMsg(er), 5000); return; }
  finally { xepDang = 0; }
  if (xtMan() !== man) return;
  if (!ds.length) { toast('Không còn ai nhận được ca này mà không trùng ca, nghỉ hoặc quá giờ tuần. Đổi ca của người khác hoặc tự xếp ở dưới.', 6000); return; }
  sheet('Xếp vào ' + c.ten_ca + ' ' + c.ten_ngay, ds.map(function (n) { return { value: n.nhan_vien, label: n.ho_ten, phu: 'Đã xếp ' + n.gio + ' giờ tuần này' + (n.loai_nv ? ' · ' + n.loai_nv : '') }; }), '', async function (it) {
    if (xepDang) return;
    xepDang = 1;
    try { await api('vagabond.lich_tu_chay.xep_vao', Object.assign({ nhan_vien: it.value }, ts)); toast('Đã xếp ' + it.label + ' và báo người đó.', 3500); }
    catch (er) { toast(errMsg(er), 5000); }
    finally { xepDang = 0; }
    await xtDocLai(man);
  }, ds.length > 7);
}
