/* ==================== v703 Bảng chấm công (bản vẽ 2, màn 7) ====================

Hôm nay: ô đếm (Đã vào, Đi muộn, Chưa chấm, Nghỉ phép) bấm được để lọc, người cần chú ý
đứng đầu. Tuần, Tháng: mỗi người một dòng (công, giờ, đi muộn, quên chấm), mặc định chỉ người
Cần xem. Chạm một người: các ca, sửa giờ (phải ghi lý do, giờ quản lý sửa dùng để tính công).
Kế toán khoá kỳ tháng và xuất gửi Phòng Nhân sự. Máy chủ: cham_cong.bang_cong. */

var bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '' };
var bcKq = null;
/* v794: thẻ Gửi Phòng Nhân sự của tháng đang xem (luong_ky.tinh_trang); null khi người xem không
   phải Kế toán, giám đốc hay Phòng Nhân sự (máy chủ chặn, màn ẩn thẻ). */
var bcPns = null;

/* THUẦN v794: thẻ tự khoá kỳ và gửi tệp tính lương. t: kết quả luong_ky.tinh_trang. */
function bcThePns(t) {
  if (!t) return '';
  var ky = t.ky || {}, thang = String(t.thang || ''), tt = thang.slice(5) + '/' + thang.slice(0, 4);
  var tu = String(t.gui_luong_tu || '');
  var dong = [];
  if (+ky.khoa) dong.push('Đã khoá bản ' + (ky.ban || 1) + ' lúc ' + h(ky.luc || '') + (+ky.tu_dong ? ' (máy tự khoá)' : '') + '.');
  else if (+t.ngay_khoa_ky) dong.push('Máy tự khoá vào ngày ' + t.ngay_khoa_ky + ' tháng sau khi không còn dòng Cần sửa, rồi tự gửi tệp.' + (+ky.ban ? ' Kỳ đã mở lại để sửa: khoá lại tay khi sửa xong, máy gửi bản thay thế.' : ''));
  else dong.push('Tự khoá đang tắt trong Cài đặt chấm công, nhóm Bảng công. Kế toán bấm Khoá kỳ thì máy gửi tệp.');
  var luu = [];
  if (!+t.co_email) luu.push(['Chưa có email Phòng Nhân sự: Kế toán điền ở Cài đặt nhân sự.', '#b42318']);
  if (tu && thang < tu) luu.push(['Tháng ' + tt + ' chạy thử song song iPOS: khoá được nhưng chưa tự gửi (tự gửi từ tháng ' + tu.slice(5) + '/' + tu.slice(0, 4) + ').', '#475467']);
  var luot = (t.luot || []).map(function (r) {
    var phu = [r.luc ? 'lúc ' + r.luc : '', r.nhan ? 'tới ' + r.nhan : '', r.so_nguoi ? r.so_nguoi + ' người' : '', r.loi].filter(Boolean).join(' · ');
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;padding:8px 0;border-top:1px solid #f2f4f7">' +
      '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700">Bản ' + r.ban + (r.lan > 1 ? ' · lần gửi ' + r.lan : '') + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' + h(phu) + '</div>' : '') + '</div>' + ccChip(r.tt, r.mau) + '</div>';
  }).join('');
  var nut = +ky.khoa ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' +
    '<button type="button" class="btn gh" data-bcpnstai="1" style="flex:1;min-height:48px">Tải tệp tính lương</button>' +
    (+t.ke_toan ? '<button type="button" class="btn gh" data-bcpnsgui="1" style="flex:1;min-height:48px">Gửi lại</button>' : '') + '</div>' : '';
  return '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700">Gửi Phòng Nhân sự</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' + dong.join(' ') + '</div>' +
    luu.map(function (x) { return '<div style="font-size:13px;color:' + x[1] + ';margin-top:4px;line-height:1.5">' + x[0] + '</div>'; }).join('') +
    (luot || '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">Chưa có lượt gửi nào của tháng này.</div>') + nut + '</div>';
}

/* THUẦN: lọc dòng hôm nay theo ô đếm. */
function bcLocNgay(dong, loc) {
  return (dong || []).filter(function (r) {
    if (!loc) return true;
    if (loc === 'da_vao') return !!r.vao;
    if (loc === 'nghi_phep') return r.k === 'nghi_phep';
    return r.k === loc;
  });
}

async function scrBangCong() {
  frame('Bảng chấm công', ccCho('Đang tổng hợp công...'));
  try { bcKq = await api('vagabond.cham_cong.bang_cong', { che_do: bcS.che_do, ngay_xem: bcS.ngay, thang: bcS.thang }); }
  catch (e) { var k0 = frame('Bảng chấm công', ccLoi(errMsg(e), 'data-bcthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bcthu]')) go(scrBangCong, true); }; return; }
  bcPns = null;
  if (bcKq && bcKq.che_do === 'thang' && bcKq.thang) {
    try { bcPns = await api('vagabond.luong_ky.tinh_trang', { thang: bcKq.thang }); } catch (e) { bcPns = null; }
  }
  bcVe();
}

function bcVe() {
  var kq = bcKq || {}, s = bcS;
  var hC = [['hom_nay', 'Hôm nay'], ['tuan', 'Tuần'], ['thang', 'Tháng' + (kq.thang ? ' ' + String(kq.thang).slice(5) : '')]].map(function (x) {
    return ccNutChip('data-bccd="' + x[0] + '"', x[1], null, s.che_do === x[0], '#0f2b46');
  }).join('');
  var html = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + ccNhanHang('Khoảng ngày') + ccHang(hC);
  /* v703 Codex #637: chọn tháng để xem, khoá và xuất đúng kỳ (đầu tháng mới vẫn khoá được tháng trước). */
  if (kq.che_do === 'thang' && kq.thang) {
    html += ccNhanHang('Kỳ công') + ccHang(bcCacThang(kq.hom_nay || '', 4).map(function (m) {
      return ccNutChip('data-bcthang="' + m + '"', 'Tháng ' + m.slice(5) + '/' + m.slice(0, 4), null, kq.thang === m, '#0f2b46');
    }).join(''));
  }
  var footer = '';
  if (kq.che_do === 'hom_nay') {
    var dem = kq.dem || {}, dong = kq.dong || [];
    var o = function (k, t, so, mau) {
      return '<button type="button" data-bcloc="' + k + '" style="flex:1;min-width:0;min-height:64px;border-radius:12px;border:' + (s.loc === k ? '2px solid ' + mau : '1px solid #e4e7ec') +
        ';background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;cursor:pointer"><span style="font-size:22px;font-weight:700;color:' + mau + '">' + (so || 0) +
        '</span><span style="font-size:13px;color:var(--ui-text-2,#475467)">' + t + '</span></button>';
    };
    html += ccNhanHang('Trạng thái') + '<div style="display:flex;flex-direction:row;gap:6px">' + o('da_vao', 'Đã vào', dem.da_vao, '#067647') + o('di_muon', 'Đi muộn', dem.di_muon, '#b54708') +
      o('chua_cham', 'Chưa chấm', dem.chua_cham, '#b42318') + o('nghi_phep', 'Nghỉ phép', dem.nghi_phep, '#475467') + '</div>' +
      ccNhanHang('Khác') + ccHang([['', 'Tất cả', dong.length], ['ve_som', 'Về sớm', dem.ve_som], ['quen_ra', 'Quên chấm ra', dem.quen_ra], ['phat_sinh', 'Ca phát sinh', dem.phat_sinh], ['nghi_khong_phep', 'Nghỉ không phép', dem.nghi_khong_phep]]
        .map(function (x) { return ccNutChip('data-bcloc="' + x[0] + '"', x[1], x[2] || 0, s.loc === x[0], '#4338ca'); }).join('')) + '</div>';
    var ds = bcLocNgay(dong, s.loc);
    html += !dong.length ? '<div class="emp"><div class="e1">🗓️</div><div>Hôm nay chưa có ca nào trong lịch đã gửi.</div></div>' :
      (!ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có ai khớp bộ lọc.</div></div>' :
        '<div class="card" style="padding:0 16px">' + ds.map(function (r, i) {
          return '<div role="button" tabindex="0" data-phim="1" data-bcca="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
            '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
            h([r.ten_ca, r.vao ? 'vào ' + r.vao : '', r.ra ? 'ra ' + r.ra : '', (r.sua_vao || r.sua_ra) ? 'đã sửa giờ' : ''].filter(Boolean).join(' · ')) + '</div></div>' + ccChip(r.chu, r.mau) + '</div>';
        }).join('') + '</div>');
  } else {
    var ng = kq.nguoi || [];
    var can = ng.filter(function (x) { return x.mau !== 'g'; });
    var bpDs = {};
    ng.forEach(function (x) { if (x.bo_phan) bpDs[x.bo_phan] = 1; });
    html += ccNhanHang('Trạng thái') + ccHang(ccNutChip('data-bcloc=""', 'Cần xem', can.length, s.loc === '', '#b42318') + ccNutChip('data-bcloc="tat_ca"', 'Tất cả', ng.length, s.loc === 'tat_ca', '#0d9488')) +
      ccNhanHang('Bộ phận') + ccHang([ccNutChip('data-bcbp=""', 'Mọi bộ phận', null, !s.bp, '#4338ca')].concat(Object.keys(bpDs).sort().map(function (b) { return ccNutChip('data-bcbp="' + h(b) + '"', b, null, s.bp === b, '#4338ca'); })).join('')) + '</div>';
    var ds2 = (s.loc === 'tat_ca' ? ng : can).filter(function (x) { return !s.bp || x.bo_phan === s.bp; });
    html += bcPns && kq.che_do === 'thang' ? bcThePns(bcPns) :
      (kq.ky && +kq.ky.khoa ? '<div class="card" style="padding:10px 16px;font-size:13px;color:#067647">Kỳ công đã khoá lúc ' + h(String(kq.ky.khoa_luc || '').slice(0, 16)) + '.</div>' : '');
    html += !ng.length ? '<div class="emp"><div class="e1">🗓️</div><div>Chưa có ca nào trong khoảng này.</div></div>' :
      (!ds2.length ? '<div class="emp"><div class="e1">✅</div><div>Không có ai cần xem. Chọn Tất cả để xem mọi người.</div></div>' :
        '<div class="card" style="padding:0 16px">' + ds2.map(function (x, i) {
          var t = x.tong;
          return '<div role="button" tabindex="0" data-phim="1" data-bcnguoi="' + h(x.nhan_vien) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
            '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
            h([t.cong + ' công', t.gio + ' giờ', t.di_muon ? 'đi muộn ' + t.di_muon + ' lần' : '', (t.quen_vao + t.quen_ra) ? 'quên chấm ' + (t.quen_vao + t.quen_ra) : '', t.nghi_phep ? 'phép ' + t.nghi_phep : ''].filter(Boolean).join(' · ')) +
            '</div></div>' + ccChip(x.chu, x.mau) + '</div>';
        }).join('') + '</div>');
    /* v712: ai xem được bảng công tháng thì xuất được Excel (tệp chỉ gồm người trong phạm vi của họ); khoá kỳ vẫn chỉ Kế toán, giám đốc. */
    if (kq.che_do === 'thang') {
      footer = '<div style="display:flex;flex-direction:row;gap:8px">' + (+kq.ke_toan ? '<button type="button" class="btn gh" data-bckhoa="1" style="flex:1;min-height:48px">' + (kq.ky && +kq.ky.khoa ? 'Mở khoá kỳ' : 'Khoá kỳ tháng ' + String(kq.thang).slice(5)) + '</button>' : '') +
        '<button type="button" class="btn" data-bcxuat="1" style="flex:1;min-height:48px">Xuất Excel</button></div>';
    }
  }
  if (kq.che_do === 'hom_nay') footer = '<button type="button" class="btn" data-bcxuatngay="1" style="min-height:48px">Xuất Excel</button>';
  var k = frame('Bảng chấm công', html + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  k.onclick = bcBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bcBam;
}

async function bcSuaGio(r) {
  /* v787: tài khoản Phòng Nhân sự chỉ xem (công tắc duyệt trên app tắt) thì không mở hộp sửa giờ. */
  if (bcKq && bcKq.sua_gio === 0) { toast('Tài khoản đang chỉ xem bảng công. Kế toán hoặc giám đốc sửa giờ.', 4500); return; }
  var vao = await hoiChu('Sửa giờ ' + r.ho_ten, 'Giờ vào (để trống nếu giữ giờ chấm), dạng 06:00', r.sua_vao || r.vao || '', {});
  if (vao == null) return;
  var ra = await hoiChu('Sửa giờ ' + r.ho_ten, 'Giờ ra (để trống nếu giữ giờ chấm), dạng 14:30', r.sua_ra || r.ra || '', {});
  if (ra == null) return;
  var ly = await hoiChu('Lý do sửa giờ', 'Lý do (lưu cùng tên người sửa)', '', {});
  if (ly == null) return;
  if (!String(ly).trim()) { toast('Ghi lý do sửa giờ.', 3000); return; }
  try { await api('vagabond.cham_cong.sua_gio', { ma: r.ma, vao: vao, ra: ra, ly_do: ly }); toast('Đã sửa giờ.', 3000); go(scrBangCong, true); }
  catch (er) { toast(errMsg(er), 5000); }
}

function bcCacThang(homNay, so) {
  /* THUẦN: tháng hiện tại và các tháng trước, dạng YYYY-MM, mới nhất trước. */
  var y = +String(homNay).slice(0, 4), m = +String(homNay).slice(5, 7), ra = [];
  if (!y || !m) return ra;
  for (var i = 0; i < so; i++) {
    ra.push(y + '-' + (m < 10 ? '0' : '') + m);
    m -= 1; if (m < 1) { m = 12; y -= 1; }
  }
  return ra;
}

async function bcBam(e) {
  var t, kq = bcKq || {};
  if ((t = e.target.closest('[data-bcthang]'))) { bcS.thang = t.getAttribute('data-bcthang'); bcS.loc = ''; go(scrBangCong, true); return; }
  if ((t = e.target.closest('[data-bccd]'))) { bcS.che_do = t.getAttribute('data-bccd'); bcS.loc = ''; go(scrBangCong, true); return; }
  if ((t = e.target.closest('[data-bcloc]'))) { var v = t.getAttribute('data-bcloc'); bcS.loc = bcS.loc === v && kq.che_do === 'hom_nay' ? '' : v; bcVe(); return; }
  if ((t = e.target.closest('[data-bcbp]'))) { bcS.bp = t.getAttribute('data-bcbp'); bcVe(); return; }
  if ((t = e.target.closest('[data-bcca]'))) {
    var r = (kq.dong || []).filter(function (x) { return x.ma === t.getAttribute('data-bcca'); })[0];
    if (r) bcSuaGio(r);
    return;
  }
  if ((t = e.target.closest('[data-bcnguoi]'))) {
    var x = (kq.nguoi || []).filter(function (n) { return n.nhan_vien === t.getAttribute('data-bcnguoi'); })[0];
    if (!x) return;
    sheet(x.ho_ten, x.dong.map(function (d) {
      return { value: d.ma, label: d.ten_ngay + ' · ' + d.ten_ca + ' · ' + d.chu, phu: [d.vao ? 'vào ' + d.vao : 'chưa vào', d.ra ? 'ra ' + d.ra : 'chưa ra', (d.sua_vao || d.sua_ra) ? 'đã sửa' : ''].filter(Boolean).join(' · ') };
    }), '', function (it) { var d = x.dong.filter(function (y) { return y.ma === it.value; })[0]; if (d) bcSuaGio(Object.assign({ ho_ten: x.ho_ten }, d)); }, x.dong.length > 7);
    return;
  }
  if (e.target.closest('[data-bckhoa]')) {
    var mo = kq.ky && +kq.ky.khoa;
    var can = (kq.nguoi || []).filter(function (n) { return n.mau === 'r'; }).length;
    if (!await hoiCo(mo ? 'Mở khoá kỳ công?' : 'Khoá kỳ công tháng ' + String(kq.thang).slice(5) + '?',
      mo ? 'Quản lý sửa được giờ của tháng này trở lại. Khoá lại sau khi sửa thì máy gửi Phòng Nhân sự bản thay thế.' :
        ((can ? 'Còn ' + can + ' người có dòng cần sửa. ' : '') + 'Khoá xong quản lý không sửa giờ tháng này nữa, máy gửi tệp tính lương cho Phòng Nhân sự.'), mo ? 'Mở khoá' : 'Khoá kỳ', !mo && can > 0)) return;
    try { await api('vagabond.cham_cong.khoa_ky', { thang: kq.thang, mo: mo ? 1 : 0 }); go(scrBangCong, true); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if (e.target.closest('[data-bcpnstai]')) {
    try { var x3 = await api('vagabond.luong_ky.tai_tep', { thang: kq.thang }); bcTaiVe(x3.ten, x3.tep); toast('Đã tải ' + x3.ten + '.', 3500); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if (e.target.closest('[data-bcpnsgui]')) {
    if (!await hoiCo('Gửi lại tệp tính lương?', 'Máy gửi lại bản mới nhất của tháng ' + String(kq.thang).slice(5) + ' tới email Phòng Nhân sự trong Cài đặt nhân sự.', 'Gửi lại')) return;
    try { await api('vagabond.luong_ky.gui_lai', { thang: kq.thang }); toast('Đã xếp gửi lại. Xem trạng thái sau vài phút.', 4000); go(scrBangCong, true); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if (e.target.closest('[data-bcxuatngay]')) { nsXuat('cong_ngay', { ngay: kq.ngay, chi: bcLocNgay(kq.dong || [], bcS.loc).map(function (r) { return r.ma; }) }); return; }
  if (e.target.closest('[data-bcxuat]')) {
    try {
      var x2 = await api('vagabond.cham_cong.xuat', { thang: kq.thang });
      bcTaiVe(x2.ten, x2.tep);
      toast('Đã tải ' + x2.ten + (kq.ky && +kq.ky.khoa ? '.' : '. Kỳ chưa khoá, dòng đầu tệp có ghi.'), 4000);
    } catch (er) { toast(errMsg(er), 5000); }
  }
}
