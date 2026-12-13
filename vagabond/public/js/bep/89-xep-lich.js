/* ==================== v703 Xếp lịch (bản vẽ 2, màn 6) ====================

Chọn điểm làm và bộ phận, xếp theo từng ngày trong tuần, chấm đỏ dưới ngày còn ca thiếu
người. Mỗi ca một thẻ: người đã xếp (bỏ bằng dấu ×), + Thêm người mở ô tìm tên; ai đã được
duyệt nghỉ hoặc đã có ca cùng giờ thì hiện mờ kèm lý do. Chép tuần trước, Gửi lịch cả tuần:
chưa gửi là Nháp, nhân viên chưa thấy. Máy chủ kiểm phạm vi, trùng giờ (cham_cong.py). */

var xepS = { tuan: '', diem: '', bo_phan: '', ngay: '' };
var xepKq = null;

/* THUẦN: ngày trong tuần còn ca thiếu người (theo số người cần của ca). */
function xepThieu(kq, ngay) {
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
  frame('Xếp lịch', ccCho('Đang đọc lịch tuần...'));
  try { xepKq = await api('vagabond.cham_cong.xep_lich_xem', { tuan: xepS.tuan, diem: xepS.diem, bo_phan: xepS.bo_phan }); }
  catch (e) { var k0 = frame('Xếp lịch', ccLoi(errMsg(e), 'data-xlthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-xlthu]')) go(scrXepLich, true); }; return; }
  xepS.tuan = xepKq.tuan; xepS.diem = xepKq.diem; xepS.bo_phan = xepKq.bo_phan;
  if (!xepS.ngay || xepS.ngay < xepS.tuan || xepS.ngay > ccCong(xepS.tuan, 6)) xepS.ngay = (xepKq.hom_nay >= xepS.tuan && xepKq.hom_nay <= ccCong(xepS.tuan, 6)) ? xepKq.hom_nay : xepS.tuan;
  xepVe();
}

function xepVe() {
  var kq = xepKq || {}, s = xepS;
  if (!(kq.ca || []).length) {
    var k0 = frame('Xếp lịch', '<div class="emp"><div class="e1">🗓️</div><div style="line-height:1.55">Chưa có ca làm việc nào cho bộ phận này. Kế toán khai ca ở Cài đặt chấm công, nhóm Ca làm việc.</div></div>' +
      xepLoc(kq));
    k0.onclick = xepBam;
    var vf0 = k0.parentNode && k0.parentNode.querySelector('.vf');
    if (vf0) vf0.onclick = xepBam;
    return;
  }
  var thu = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
  /* v801 #749 NS11: ở 360 px nút ngày chỉ rộng 39 px. Khe 4 px, lề 8 px, mỗi nút tối thiểu 44 px. */
  var ngay = '<div style="display:flex;flex-direction:row;gap:4px;margin:0 8px 8px">' + thu.map(function (t, i) {
    var d = ccCong(s.tuan, i), chon = d === s.ngay, thieu = xepThieu(kq, d);
    return '<button type="button" data-xlngay="' + d + '" aria-label="' + t + ' ' + ccDm(d) + (thieu ? ' còn thiếu người' : '') + '" style="flex:1;min-width:44px;min-height:60px;border-radius:12px;border:1px solid #e4e7ec;' +
      'background:' + (chon ? '#0f2b46' : '#fff') + ';color:' + (chon ? '#fff' : 'var(--ui-ink,#101828)') + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer">' +
      '<span style="font-size:13px;opacity:.8">' + t + '</span><span style="font-size:16px;font-weight:700">' + d.slice(8) + '</span>' +
      '<span style="width:6px;height:6px;border-radius:50%;background:' + (thieu ? '#d92d20' : '#16a34a') + '"></span></button>';
  }).join('') + '</div>';
  var the = (kq.ca || []).map(function (c) {
    var ng = (kq.dong || []).filter(function (r) { return r.ngay === s.ngay && r.ca === c.ma && r.trang_thai !== 'Đã huỷ' && r.trang_thai !== 'Đăng ký'; });
    /* v706: người tự đăng ký ca này, chưa vào lịch. Nhận thì thành nháp, Gửi lịch cả tuần như cũ. */
    var dk = (kq.dong || []).filter(function (r) { return r.ngay === s.ngay && r.ca === c.ma && r.trang_thai === 'Đăng ký'; });
    var du = +c.so_nguoi ? ng.length >= +c.so_nguoi : true;
    /* v801 #749 NS01: tên ca và giờ cài đặt hiện tách nhau; tên ghi giờ khác giờ cài đặt thì báo đỏ một dòng. */
    var g = ccGioCa(c);
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(c.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([g.gio || (c.vao + ' - ' + c.ra), g.dai ? ccDoDai(g.dai - Math.min(+c.nghi_giua || 0, g.dai)) + ' làm' : ''].filter(Boolean).join(' · ')) + '</div></div>' +
      (+c.so_nguoi ? ccChip((du ? 'Đủ ' : 'Thiếu ' + (c.so_nguoi - ng.length) + ' · ') + ng.length + '/' + c.so_nguoi, du ? 'g' : 'r') : '') + '</div>' +
      (g.lech_ngan ? '<div role="alert" style="font-size:13px;font-weight:700;color:#b42318;margin-top:6px">' + h(g.lech_ngan) + '</div>' : '') +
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
  var k = frame('Xếp lịch', xepLoc(kq) + tuan + mau + nsNutXuat('data-xlxuat="1"', 'Xuất Excel lịch tuần') + bangDk + ngay + the + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px">' +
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
  var hB = (kq.ds_bo_phan || []).map(function (b) { return ccNutChip('data-xlbp="' + h(b.ma) + '"', b.ten, null, s.bo_phan === b.ma, '#4338ca'); }).join('');
  return '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + ccNhanHang('Điểm làm') +
    (hD ? ccHang(hD) : '<div style="font-size:13px;color:#b42318">Chưa khai điểm làm. Kế toán khai ở Cài đặt chấm công.</div>') +
    ccNhanHang('Bộ phận') + ccHang(hB) + '</div>';
}

var xepDang = 0;
async function xepBam(e) {
  var t, kq = xepKq || {};
  if ((t = e.target.closest('[data-xldiem]'))) { xepS.diem = t.getAttribute('data-xldiem'); go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xlbp]'))) { xepS.bo_phan = t.getAttribute('data-xlbp'); go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xltuan]'))) { xepS.tuan = ccCong(xepS.tuan, +t.getAttribute('data-xltuan')); xepS.ngay = ''; go(scrXepLich, true); return; }
  if ((t = e.target.closest('[data-xlngay]'))) { xepS.ngay = t.getAttribute('data-xlngay'); xepVe(); return; }
  if (xepDang) return;
  if ((t = e.target.closest('[data-xlthem]'))) {
    var c = (kq.ca || []).filter(function (x) { return x.ma === t.getAttribute('data-xlthem'); })[0];
    var muc = (kq.nhan_vien || []).map(function (n) {
      var ly = xepLyDo(kq, n.nhan_vien, xepS.ngay, c);
      return { value: n.nhan_vien, label: n.ho_ten + (ly ? ' (không thêm được)' : ''), phu: ly || n.loai_nv || '' , mo: !!ly };
    });
    if (!muc.length) { toast('Bộ phận chưa có nhân viên nào trên app.', 3500); return; }
    sheet('Thêm người vào ' + c.ten + ' ' + ccDm(xepS.ngay), muc, '', async function (it) {
      if (it.mo) { toast(it.phu, 3500); return; }
      xepDang = 1;
      try { await api('vagabond.cham_cong.xep_them', { ngay_ca: xepS.ngay, ca: c.ma, nhan_vien: it.value, diem: xepS.diem }); go(scrXepLich, true); }
      catch (er) { toast(errMsg(er), 5000); }
      finally { xepDang = 0; }
    }, muc.length > 7);
    return;
  }
  var viec = null, ts = { tuan: xepS.tuan, diem: xepS.diem, bo_phan: xepS.bo_phan };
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
    if (!await hoiCo('Nhận hết đăng ký tuần này?', 'Các ca nhân viên đăng ký vào lịch dạng nháp. Trùng giờ hoặc đang nghỉ thì bỏ qua. Xong bấm Gửi lịch cả tuần.', 'Nhận hết')) return;
    viec = ['vagabond.cham_cong.xep_nhan_het', ts];
  }
  else if (e.target.closest('[data-xlchep]')) {
    if (!await hoiCo('Chép lịch tuần trước?', 'Các ca tuần trước của bộ phận này được chép sang tuần ' + ccDm(xepS.tuan) + ' dạng nháp. Người đã nghỉ, đã có ca cùng giờ thì bỏ qua.', 'Chép lịch')) return;
    viec = ['vagabond.cham_cong.chep_tuan_truoc', ts];
  } else if (e.target.closest('[data-xlgui]')) {
    if (!await hoiCo('Gửi lịch cả tuần?', 'Nhân viên thấy ca trong Lịch làm việc ngay sau khi gửi.', 'Gửi lịch')) return;
    viec = ['vagabond.cham_cong.gui_lich', ts];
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
