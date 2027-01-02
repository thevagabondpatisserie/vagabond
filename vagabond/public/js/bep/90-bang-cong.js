/* ==================== v703 Bảng chấm công (bản vẽ 2, màn 7) ====================

Hôm nay: ô đếm (Đã vào, Đi muộn, Chưa chấm, Nghỉ phép) bấm được để lọc, người cần chú ý
đứng đầu. Tuần, Tháng: mỗi người một dòng (công, giờ, đi muộn, quên chấm), mặc định chỉ người
Cần xem. Chạm một người: các ca. v823: chạm một ca mở màn Chi tiết ca (giờ máy chấm, giờ công,
số công, nhật ký sửa giờ); sửa giờ ở cuối màn đó, phải chọn lý do, mỗi lần sửa thêm một dòng nhật ký
và nhân viên nhận thông báo.
Kế toán khoá kỳ tháng và xuất gửi Phòng Nhân sự. Máy chủ: cham_cong.bang_cong. */

/* diem (v1300): mã chi nhánh đang lọc. v1305: bp bộ phận, loai loại nhân viên, tim tên đang tìm: giữ nguyên khi đổi
   Ngày, Tuần, Tháng; ca (ca làm) chỉ ở Ngày, vd (vấn đề) chỉ ở Tuần, Tháng. ngay: ngày hay tuần đang chọn, rỗng là hôm nay. */
var bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '', diem: '', bp: '', loai: '', ca: '', vd: '', tim: '' };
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
  /* v1418: tệp có tiền thưởng, hoa hồng từng người nên chỉ kế toán trưởng, giám đốc và Phòng Nhân sự tải được. */
  var nut = +ky.khoa && +t.xem_tep ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' +
    '<button type="button" class="btn gh" data-bcpnstai="1" style="flex:1;min-height:48px">Tải tệp tính lương</button>' +
    (+t.gui_duoc ? '<button type="button" class="btn gh" data-bcpnsgui="1" style="flex:1;min-height:48px">Gửi lại</button>' : '') + '</div>' : '';
  return '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700">Gửi Phòng Nhân sự</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' + dong.join(' ') + '</div>' +
    luu.map(function (x) { return '<div style="font-size:13px;color:' + x[1] + ';margin-top:4px;line-height:1.5">' + x[0] + '</div>'; }).join('') +
    (luot || '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">Chưa có lượt gửi nào của tháng này.</div>') + nut +
    (+t.ke_toan ? '<button type="button" class="btn gh" data-bcpnstrang="1" style="margin:8px 0 0;min-height:48px">Trang nhân sự và người được xem</button>' : '') + '</div>';
}

/* THUẦN: lọc dòng hôm nay theo ô đếm. */
function bcLocNgay(dong, loc) {
  return (dong || []).filter(function (r) {
    return locQua(loc, function (k) { return k === 'da_vao' ? !!r.vao : k === 'phat_sinh' ? !!+r.phat_sinh : r.k === k; });
  });
}

/* THUẦN v823, v869: dòng phụ thứ hai của một ca: giờ công và số công. Ca phát sinh chỉ ghi số giờ (anh
   Việt chốt 16/12/2026: tính theo giờ tháng, công chốt ở bảng công tháng). Ca phát sinh còn chờ
   duyệt từ trước bản 823 thì chưa tính công. Ca chưa xong (đang làm, chưa chấm) không ghi số. */
function bcCongChu(r, gioChuan) {
  if (!r) return '';
  var ps = +r.phat_sinh;
  /* v869 (anh Việt 16/12/2026): Ca phát sinh tính theo giờ tháng, ngày chỉ ghi số giờ, không ghi công. */
  var dau = ps ? 'Tính theo giờ tháng' : '';
  if (ps && r.trang_thai === 'Chờ duyệt') return [dau, 'chờ duyệt, chưa tính'].filter(Boolean).join(' · ');
  var xong = (+r.gio_cong > 0) || (+r.cong > 0) || (!!r.ra && ['dung_gio', 'di_muon', 've_som'].indexOf(r.k) >= 0);
  if (!xong) return dau;
  return ps ? dau + ' · ' + bcSo(r.gio_cong) + ' giờ' : bcSo(r.gio_cong) + ' giờ · ' + bcSo(r.cong) + ' công';
}
/* THUẦN v823: số giờ, số công dạng Việt Nam (dấu phẩy thập phân, tối đa hai số lẻ). */
function bcSo(n) { return String(Math.round((+n || 0) * 100) / 100).replace('.', ','); }

/* THUẦN v823: một dòng nhật ký sửa giờ để hiện. */
function bcNhatKyChu(x) {
  var doi = [];
  if ((x.vao_cu || '') !== (x.vao_moi || '')) doi.push('vào ' + (x.vao_cu || 'trống') + ' thành ' + (x.vao_moi || 'trống'));
  if ((x.ra_cu || '') !== (x.ra_moi || '')) doi.push('ra ' + (x.ra_cu || 'trống') + ' thành ' + (x.ra_moi || 'trống'));
  if (x.nguon === 'cu') doi = [[x.vao_moi ? 'vào ' + x.vao_moi : '', x.ra_moi ? 'ra ' + x.ra_moi : ''].filter(Boolean).join(', ') || 'giữ giờ chấm'];
  var luc = String(x.luc || '');
  var dau = x.nguon === 'cu' ? 'Lần sửa trước khi có nhật ký' : (luc ? luc.slice(8, 10) + '/' + luc.slice(5, 7) + ' ' + luc.slice(11, 16) : '');
  return { dau: [dau, x.ten || x.nguoi || ''].filter(Boolean).join(' · '), doi: (doi.join(', ') || 'giữ giờ cũ') + (x.nguon === 'bo_sung' ? ' (duyệt Bổ sung công)' : ''), ly_do: x.ly_do || '' };
}

/* v1079: mở từ thông báo Vào ca, Ra ca (/bang-cham-cong?ca=...): vào thẳng Chi tiết ca, lùi về là Bảng chấm công. */
var bcMoSan = '';
try { bcMoSan = ccCaTuDiaChi(location.search, location.pathname, '/bang-cham-cong'); } catch (eBcMo) { }
/* Đang xem Chi tiết ca mà chưa sửa gì: thông báo sau mở thẳng, không hỏi phần chưa lưu. */
function bcChiXem() {
  var x = bcCa.kq || {}, st = bcCa.sua || {}, g = document.querySelector('#bcca_ghi');
  return S.stack[S.stack.length - 1] === scrBcCa && !st.ly && !(g ? g.value : st.ghi) && (st.vao || '') === (x.vao_dung || '') && (st.ra || '') === (x.ra_dung || '');
}
function bcMoTuThongBao(ma) {
  if (!ma) return go(scrBangCong);
  if (S.stack[S.stack.length - 1] !== scrBcCa) return bcMoCa(ma);
  bcCa = { ma: ma, kq: null, sua: null };
  go(scrBcCa, true);
}

async function scrBangCong() {
  if (bcMoSan) { var mo = bcMoSan; bcMoSan = ''; bcMoCa(mo); return; }
  frame('Bảng chấm công', ccCho('Đang tổng hợp công...'));
  /* v1300: đổi chi nhánh, đổi tháng liên tiếp thì câu trả lời của lượt cũ không đè lên lượt mới. */
  var conMan = vgbManNay(scrBangCong), kq, pns = null;
  try { kq = await api('vagabond.cham_cong.bang_cong', { che_do: bcS.che_do, ngay_xem: bcS.ngay, thang: bcS.thang, diem: bcS.diem || '' }); }
  catch (e) { if (!conMan()) return; var k0 = frame('Bảng chấm công', ccLoi(errMsg(e), 'data-bcthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bcthu]')) go(scrBangCong, true); }; return; }
  if (kq && kq.che_do === 'thang' && kq.thang) {
    try { pns = await api('vagabond.luong_ky.tinh_trang', { thang: kq.thang }); } catch (e) { pns = null; }
  }
  if (!conMan()) return;
  bcKq = kq; bcPns = pns;
  bcVe();
}

/* THUẦN v1300: tên gọn trên chip (tối đa 16 ký tự, cắt giữa hai chữ). Từ v1327 các tên cắt ra trùng nhau thì bỏ đoạn
   đầu giống nhau, giữ phần giúp phân biệt ("Ca Sáng…", "Ca Tối…"). Tên đủ nằm ở data-lcgdu cho bảng chọn. */
function bcTenChip(ten, moi) {
  var cat = function (s) { return s.length > 16 ? (s.slice(0, 16).replace(/\s+\S*$/, '').slice(0, 15)) + '…' : s; };
  var gon = cat(ten), nhom = (moi || []).filter(function (x) { return cat(x) === gon; });
  if (gon === ten || nhom.length < 2) return gon;
  var tu = nhom.map(function (x) { return x.split(/\s+/); }), chung = 0;
  while (tu.every(function (t) { return t.length > chung + 1 && t[chung] === tu[0][chung]; })) chung++;
  var rieng = function (bo) { return function (x) { return cat(x.split(/\s+/).slice(bo).join(' ')); }; };
  var cach = [rieng(Math.max(chung - 1, 0)), rieng(chung), function (x) { return '…' + x.slice(-15).trim(); }];
  var hop = cach.filter(function (f) { return nhom.map(f).filter(function (x) { return x === f(ten); }).length === 1; })[0];
  return (hop || cach[2])(ten);
}
/* THUẦN v1305: một hàng lọc của màn: chip "mọi" đứng đầu, mỗi mục một chip, giá trị đang chọn luôn có mặt để bỏ được
   dù kỳ này không ai có. Chỉ một mục mà chưa lọc thì không bày. ds: [{ k, ten, so }]. */
function bcHangChon(ten, attr, moi, dang, ds) {
  ds = (ds || []).slice();
  locTri(dang).ds.forEach(function (k) { if (!ds.some(function (d) { return d.k === k; })) ds.push({ k: k, ten: bcTenNho[attr + k] || 'Mục đang chọn' }); });
  if (ds.length < 2 && !dang) return null;
  var ca = ds.map(function (d) { bcTenNho[attr + d.k] = d.ten; return d.ten; });
  return { ten: ten, tap: dang || '', html: ccHang(ccNutChip(attr + '=""', moi, null, !dang, '#0d9488') + ds.map(function (d) {
    return ccNutChip(attr + '="' + h(d.k) + '" data-lcgdu="' + h(d.ten) + '" title="' + h(d.ten) + '"', h(bcTenChip(d.ten, ca)), d.so, dang === d.k, '#0d9488');
  }).join('')) };
}
/* Tên của các mục từng hiện, để mục đang lọc mà kỳ này không có ai vẫn ghi đúng tên. */
var bcTenNho = {};
/* THUẦN v1300: hàng lọc Chi nhánh. Máy chủ chỉ trả chi nhánh người xem được thấy; chỉ có một thì không cần hàng này. */
function bcLocDiem(kq) {
  return bcHangChon('Chi nhánh', 'data-bcdiem', 'Mọi chi nhánh', kq.diem, (kq.ds_diem || []).map(function (d) { return { k: d.ma, ten: d.ten }; }));
}
/* THUẦN: các mục khác nhau của một ô trong các dòng, xếp theo tên. doc(dòng) trả { k, ten }. */
function bcMuc(dong, doc) {
  var co = {};
  (dong || []).forEach(function (r) { var x = doc(r); if (x && x.k) co[x.k] = x.ten || x.k; });
  return Object.keys(co).map(function (k) { return { k: k, ten: co[k] }; }).sort(function (a, b) { return a.ten.localeCompare(b.ten, 'vi'); });
}
function bcCaCua(r) { return { k: r.ca || (+r.phat_sinh ? '_ps' : ''), ten: r.ten_ca || 'Ca phát sinh' }; }
function bcLoaiCua(r) { return { k: r.loai_nv || '_trong', ten: r.loai_nv || 'Chưa ghi loại' }; }

/* THUẦN v1305: từng vấn đề của một người trong kỳ, đọc từ tổng đã cộng (tong_hop của máy chủ). */
var BC_VD = [
  ['di_muon', 'Đi muộn', function (t) { return +t.di_muon > 0; }],
  ['ve_som', 'Về sớm', function (t) { return +t.ve_som > 0; }],
  ['quen_cham', 'Quên chấm', function (t) { return (+t.quen_vao || 0) + (+t.quen_ra || 0) > 0; }],
  ['nghi_khong_phep', 'Nghỉ không phép', function (t) { return +t.nghi_khong_phep > 0; }],
  ['nghi_phep', 'Nghỉ phép', function (t) { return +t.nghi_phep > 0; }],
  ['phat_sinh', 'Ca phát sinh', function (t) { return +t.phat_sinh > 0 || +t.gio_ps > 0; }],
  ['tang_ca', 'Tăng ca', function (t) { return (+t.tc_15 || 0) + (+t.tc_20 || 0) + (+t.tc_30 || 0) > 0; }],
  ['thieu_gio', 'Thiếu tiếng', function (t) { return +t.thieu_ps_gio > 0; }]
];
function bcCoVd(t, k) { return BC_VD.some(function (v) { return v[0] === k && v[2](t || {}); }); }

/* THUẦN v1305: lọc chung cho mọi khoảng ngày: bộ phận, loại nhân viên; ở Ngày thêm ca làm. */
function bcLocChung(ds, s, ngay) {
  return (ds || []).filter(function (r) {
    return locKhop(s.bp, r.bo_phan) && locKhop(s.loai, bcLoaiCua(r).k) && (!ngay || locKhop(s.ca, bcCaCua(r).k));
  });
}
/* THUẦN v1305: tìm tên không cần dấu, gõ mấy chữ thì phải có đủ từng chữ. */
function bcLocTen(ds, tim) {
  var tu = vgbBoDau(tim).split(/\s+/).filter(Boolean);
  return !tu.length ? ds : (ds || []).filter(function (r) { var t = vgbBoDau(r.ho_ten); return tu.every(function (x) { return t.indexOf(x) >= 0; }); });
}
/* THUẦN: số trên các ô của Ngày, đếm theo đúng những dòng còn lại sau bộ phận, ca, loại nhân viên. */
function bcDem(ds) {
  var d = { da_vao: 0, phat_sinh: 0 };
  (ds || []).forEach(function (r) { if (r.k !== 'phat_sinh') d[r.k] = (d[r.k] || 0) + 1; if (r.vao) d.da_vao++; if (+r.phat_sinh) d.phat_sinh++; });
  return d;
}
/* THUẦN: các ca đang hiện ở Ngày. Danh sách và Xuất Excel cùng gọi. */
function bcDongHien(kq, s) { return bcLocTen(bcLocNgay(bcLocChung(kq.dong, s, true), s.loc), s.tim); }
/* THUẦN: những người qua bộ lọc ở Tuần, Tháng, CHƯA tính Cần xem. Xuất Excel dùng tập này: mặc định Cần xem chỉ để nhìn
   cho gọn, tệp xuất không vì thế mà thiếu người. */
function bcNguoiLoc(kq, s) {
  return bcLocTen(bcLocChung(kq.nguoi, s).filter(function (x) { return locQua(s.vd, function (k) { return bcCoVd(x.tong, k); }); }), s.tim);
}
/* THUẦN: người đang hiện. Đã chọn vấn đề hay gõ tên thì tìm trong mọi người, không chỉ người Cần xem. */
function bcNguoiHien(kq, s) {
  var ds = bcNguoiLoc(kq, s);
  return s.loc === 'tat_ca' || s.vd || String(s.tim || '').trim() ? ds : ds.filter(function (x) { return x.mau !== 'g'; });
}
/* THUẦN: bộ lọc đang áp gửi kèm lúc xuất, để máy chủ ghi vào dòng đầu tệp. Không lọc gì thì null. */
function bcLocGui(s, ngay) {
  var ra = {}, tim = String(s.tim || '').trim();
  [['bo_phan', s.bp], ['loai', s.loai], ['ca', ngay ? s.ca : ''], ['tinh_trang', ngay ? s.loc : ''], ['van_de', ngay ? '' : s.vd], ['ten', tim]].forEach(function (x) { if (x[1]) ra[x[0]] = x[1]; });
  return Object.keys(ra).length ? ra : null;
}

/* THUẦN: cộng số ngày vào ngày YYYY-MM-DD; thứ Hai của tuần chứa ngày đó. */
function bcCongNgay(iso, n) { var p = String(iso).split('-'); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n)).toISOString().slice(0, 10); }
function bcThuHai(iso) { var p = String(iso).split('-'); return bcCongNgay(iso, -((new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])).getUTCDay() + 6) % 7)); }
/* THUẦN v1305: hàng chọn đúng ngày, đúng tuần hay đúng tháng, theo khoảng đang xem. */
function bcHangKy(kq) {
  var hn = String(kq.hom_nay || today()), nut = function (gt, chu, on) { return ccNutChip('data-bcngay="' + gt + '"', chu, null, on, '#0f2b46'); };
  var chon = function (chu, on) { return ccNutChip('data-bcchon="1" data-khong-luu="1"', chu, null, on, '#0f2b46'); }, dang, truoc;
  if (kq.che_do === 'hom_nay') {
    dang = String(kq.ngay || hn).slice(0, 10); truoc = bcCongNgay(hn, -1);
    var khac = dang !== hn && dang !== truoc;
    return { ten: 'Ngày xem', ngay: 1, html: ccHang(nut('', 'Hôm nay', dang === hn) + nut(truoc, 'Hôm qua', dang === truoc) + chon(khac ? 'Ngày ' + dang.slice(8) + '/' + dang.slice(5, 7) + '/' + dang.slice(0, 4) : 'Chọn ngày', khac)) };
  }
  if (kq.che_do === 'tuan') {
    var nay = bcThuHai(hn); dang = String(kq.tu || nay).slice(0, 10); truoc = bcCongNgay(nay, -7);
    var khac2 = dang !== nay && dang !== truoc;
    return { ten: 'Tuần xem', ngay: 1, html: ccHang(nut('', 'Tuần này', dang === nay) + nut(truoc, 'Tuần trước', dang === truoc) + chon(khac2 ? locGonKhoang(dang, bcCongNgay(dang, 6)) : 'Chọn tuần', khac2)) };
  }
  /* v703 Codex #637: chọn tháng để xem, khoá và xuất đúng kỳ (đầu tháng mới vẫn khoá được tháng trước). */
  return !kq.thang ? null : { ten: 'Kỳ công', ngay: 1, html: ccHang(bcCacThang(hn, 4).map(function (m) {
    return ccNutChip('data-bcthang="' + m + '"', 'Tháng ' + m.slice(5) + '/' + m.slice(0, 4), null, kq.thang === m, '#0f2b46');
  }).join('')) };
}

/* Danh sách dưới hàng lọc. Gõ ô tìm chỉ vẽ lại khối này, không đụng ô đang gõ. */
function bcDanhSach(kq, s) {
  var trongDiem = kq.diem ? 'Không có ca nào ở chi nhánh đang lọc (' + h(kq.ten_diem || '') + '). Chọn Mọi chi nhánh để xem tất cả.' : '';
  var rong = function (hinh, chu) { return '<div class="emp"><div class="e1">' + hinh + '</div><div>' + chu + '</div></div>'; };
  if (kq.che_do === 'hom_nay') {
    var ng = String(kq.ngay || ''), khac = kq.hom_nay && ng !== kq.hom_nay, ds = bcDongHien(kq, s);
    if (!(kq.dong || []).length) return rong('🗓️', trongDiem || (khac ? 'Ngày ' + ng.slice(8) + '/' + ng.slice(5, 7) : 'Hôm nay') + ' chưa có ca nào trong lịch đã gửi.');
    if (!ds.length) return rong('🔎', 'Không có ai khớp bộ lọc.');
    return '<div class="card" style="padding:0 16px">' + ds.map(function (r, i) {
      return '<div role="button" tabindex="0" data-phim="1" data-bcca="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
        h([r.ten_ca, r.vao ? 'vào ' + r.vao : '', r.ra ? 'ra ' + r.ra : '', (r.sua_vao || r.sua_ra) ? 'đã sửa giờ' : ''].filter(Boolean).join(' · ')) + '</div>' +
        (bcCongChu(r, kq.gio_chuan_ps) ? '<div style="font-size:13px;color:var(--ui-ink,#101828);font-weight:600">' + h(bcCongChu(r, kq.gio_chuan_ps)) + '</div>' : '') + '</div>' + ccChip(r.chu, r.mau) + '</div>';
    }).join('') + '</div>';
  }
  if (!(kq.nguoi || []).length) return rong('🗓️', trongDiem || 'Chưa có ca nào trong khoảng này.');
  var ds2 = bcNguoiHien(kq, s);
  if (!ds2.length) return bcNguoiLoc(kq, s).length ? rong('✅', 'Không có ai cần xem. Chọn Tất cả để xem mọi người.') : rong('🔎', 'Không có ai khớp bộ lọc.');
  return '<div class="card" style="padding:0 16px">' + ds2.map(function (x, i) {
    var t = x.tong;
    return '<div role="button" tabindex="0" data-phim="1" data-bcnguoi="' + h(x.nhan_vien) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
      h([t.cong + ' công', t.gio + ' giờ', t.gio_ps != null && t.can_ps_gio != null ? 'phát sinh ' + bcSo(t.gio_ps) + '/' + bcSo(t.can_ps_gio) + ' tiếng' + (+t.thieu_ps_gio > 0 ? ', thiếu ' + bcSo(t.thieu_ps_gio) : '') : '', (+t.tc_15 || +t.tc_20 || +t.tc_30) ? 'tăng ca ' + bcSo((+t.tc_15 || 0) + (+t.tc_20 || 0) + (+t.tc_30 || 0)) + ' giờ' : '', t.di_muon ? 'đi muộn ' + t.di_muon + ' lần' : '', t.ve_som ? 'về sớm ' + t.ve_som + ' lần' : '', (t.quen_vao + t.quen_ra) ? 'quên chấm ' + (t.quen_vao + t.quen_ra) : '', t.nghi_phep ? 'phép ' + t.nghi_phep : '', t.nghi_khong_phep ? 'nghỉ không phép ' + t.nghi_khong_phep : '', +x.mot_phan ? 'còn ca ở chi nhánh khác' : ''].filter(Boolean).join(' · ')) +
      '</div></div>' + ccChip(x.chu, x.mau) + '</div>';
  }).join('') + '</div>';
}

function bcVe() {
  var kq = bcKq || {}, s = bcS, laNgay = kq.che_do === 'hom_nay';
  var hC = [['hom_nay', 'Ngày'], ['tuan', 'Tuần'], ['thang', 'Tháng' + (kq.thang ? ' ' + String(kq.thang).slice(5) : '')]].map(function (x) {
    return ccNutChip('data-bccd="' + x[0] + '"', x[1], null, s.che_do === x[0], '#0f2b46');
  }).join('');
  var goc = (laNgay ? kq.dong : kq.nguoi) || [], chung = bcLocChung(goc, s, laNgay), tenBp = kq.ten_bp || {};
  var hoLoc = [{ ten: 'Khoảng ngày', ngay: 1, html: ccHang(hC) }, bcHangKy(kq), bcLocDiem(kq)];
  var hBp = bcHangChon('Bộ phận', 'data-bcbp', 'Mọi bộ phận', s.bp, bcMuc(goc, function (r) { return { k: r.bo_phan, ten: tenBp[r.bo_phan] }; }));
  var hLoai = bcHangChon('Loại nhân viên', 'data-bcloai', 'Mọi loại', s.loai, bcMuc(goc, bcLoaiCua));
  var duoi = '<div style="padding-top:9px"><input class="tin" id="bcTim" type="search" autocomplete="off" placeholder="Tìm tên nhân viên" aria-label="Tìm tên nhân viên" value="' + h(s.tim || '') + '" style="min-height:44px"></div>' +
    (kq.diem ? '<div style="font-size:13px;line-height:1.5;padding-top:9px;color:var(--ui-text-2,#475467)">Đang xem: <b>' + h(kq.ten_diem) + '</b></div>' : '');
  var html = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">', footer = '', the = '';
  if (laNgay) {
    var dem = bcDem(chung);
    var o = function (k, t, so, mau) {
      return '<button type="button" data-bcloc="' + k + '" style="flex:1;min-width:0;min-height:64px;border-radius:12px;border:' + (s.loc === k ? '2px solid ' + mau : '1px solid #e4e7ec') +
        ';background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;cursor:pointer"><span style="font-size:22px;font-weight:700;color:' + mau + '">' + (so || 0) +
        '</span><span style="font-size:13px;color:var(--ui-text-2,#475467)">' + t + '</span></button>';
    };
    hoLoc.push({ ten: 'Tình trạng khác', tap: s.loc, html: ccHang([['', 'Tất cả', chung.length], ['ve_som', 'Về sớm', dem.ve_som], ['quen_ra', 'Quên chấm ra', dem.quen_ra], ['phat_sinh', 'Ca phát sinh', dem.phat_sinh], ['nghi_khong_phep', 'Nghỉ không phép', dem.nghi_khong_phep]]
      .map(function (x) { return ccNutChip('data-bcloc="' + x[0] + '"', x[1], x[2] || 0, s.loc === x[0], '#4338ca'); }).join('')) },
      hBp, bcHangChon('Ca làm', 'data-bccalam', 'Mọi ca', s.ca, bcMuc(goc, bcCaCua)), hLoai);
    html += locGon(hoLoc, { duoi: duoi }) + '<div style="display:flex;flex-direction:row;gap:6px">' + o('da_vao', 'Đã vào', dem.da_vao, '#067647') + o('di_muon', 'Đi muộn', dem.di_muon, '#b54708') +
      o('chua_cham', 'Chưa chấm', dem.chua_cham, '#b42318') + o('nghi_phep', 'Nghỉ phép', dem.nghi_phep, '#475467') + '</div></div>';
    footer = '<button type="button" class="btn" data-bcxuatngay="1" style="min-height:48px">Xuất Excel</button>';
  } else {
    var can = chung.filter(function (x) { return x.mau !== 'g'; });
    hoLoc.push({ ten: 'Trạng thái', html: ccHang(ccNutChip('data-bcloc=""', 'Cần xem', can.length, s.loc === '', '#b42318') + ccNutChip('data-bcloc="tat_ca"', 'Tất cả', chung.length, s.loc === 'tat_ca', '#0d9488')) },
      hBp, bcHangChon('Vấn đề', 'data-bcvd', 'Mọi vấn đề', s.vd, BC_VD.filter(function (v) { return v[0] !== 'thieu_gio' || kq.che_do === 'thang'; })
        .map(function (v) { return { k: v[0], ten: v[1], so: chung.filter(function (x) { return v[2](x.tong || {}); }).length }; })), hLoai);
    html += locGon(hoLoc, { duoi: duoi }) + '</div>';
    the = bcPns && kq.che_do === 'thang' ? bcThePns(bcPns) :
      (kq.ky && +kq.ky.khoa ? '<div class="card" style="padding:10px 16px;font-size:13px;color:#067647">Kỳ công đã khoá lúc ' + h(String(kq.ky.khoa_luc || '').slice(0, 16)) + '.</div>' : '');
    /* v712: ai xem được bảng công tháng thì xuất được Excel (tệp chỉ gồm người trong phạm vi của họ); khoá kỳ vẫn chỉ Kế toán, giám đốc. */
    footer = '<div style="display:flex;flex-direction:row;gap:8px">' + (kq.che_do === 'thang' && +kq.ke_toan ? '<button type="button" class="btn gh" data-bckhoa="1" style="flex:1;min-height:48px">' + (kq.ky && +kq.ky.khoa ? 'Mở khoá kỳ' : 'Khoá kỳ tháng ' + String(kq.thang).slice(5)) + '</button>' : '') +
      '<button type="button" class="btn" data-bcxuat="1" style="flex:1;min-height:48px">Xuất Excel</button></div>';
  }
  var k = frame('Bảng chấm công', html + the + '<div id="bcDs">' + bcDanhSach(kq, s) + '</div><div style="height:20px"></div>', { footer: footer });
  k.onclick = bcBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf'), tim = k.querySelector('#bcTim');
  if (vf) vf.onclick = bcBam;
  if (tim) tim.oninput = function () { bcS.tim = tim.value; var d = k.querySelector('#bcDs'); if (d) d.innerHTML = bcDanhSach(bcKq || {}, bcS); };
}

/* v823 màn Chi tiết ca: thay hộp Sửa giờ bật ngay khi chạm dòng (anh Việt 15/12/2026). Giờ máy chấm
   giữ nguyên, sửa giờ ở thẻ cuối màn, mỗi lần sửa thêm một dòng nhật ký. */
var bcCa = { ma: '', kq: null, sua: null };

function bcMoCa(ma) { bcCa = { ma: ma, kq: null, sua: null }; go(scrBcCa); }

async function scrBcCa() {
  frame('Chi tiết ca', ccCho('Đang tải ca...'));
  var conMan = vgbManNay(scrBcCa), kq;
  try { kq = await api('vagabond.cham_cong.chi_tiet_ca', { ma: bcCa.ma }); }
  catch (e) { if (!conMan()) return; var k0 = frame('Chi tiết ca', ccLoi(errMsg(e), 'data-bccathu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bccathu]')) go(scrBcCa, true); }; return; }
  if (!conMan()) return;     /* mở ca khác trong lúc chờ: lời đáp cũ không được đè */
  var x = bcCa.kq = kq;
  bcCa.sua = { vao: x.vao_dung || '', ra: x.ra_dung || '', ly: '', ghi: '' };
  bcCaVe();
}

function bcCaVe() {
  var x = bcCa.kq || {}, st = bcCa.sua || {};
  var o = function (nhan, gt) {
    return '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;min-height:44px;align-items:center;border-top:1px solid #f2f4f7">' +
      '<span style="font-size:14px;color:var(--ui-text-2,#475467)">' + nhan + '</span><span style="font-size:15px;font-weight:700;text-align:right">' + h(gt) + '</span></div>';
  };
  var html = '<div class="card" style="padding:12px 16px">' +
    '<div style="display:flex;flex-direction:row;align-items:flex-start;gap:10px"><div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700">' + h(x.ho_ten || '') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([x.ten_ngay, x.ten_ca, +x.phat_sinh ? '' : x.gio].filter(Boolean).join(' · ')) + '</div></div>' + ccChip(x.chu, x.mau) + '</div>' +
    '<div style="margin-top:8px">' + o('Giờ máy chấm', (x.vao ? 'vào ' + x.vao : 'chưa vào') + ' · ' + (x.ra ? 'ra ' + x.ra : 'chưa ra')) +
    (((x.vao_dung || '') !== (x.vao || '') || (x.ra_dung || '') !== (x.ra || '')) ? o('Giờ đang dùng tính công', (x.vao_dung ? 'vào ' + x.vao_dung : 'chưa vào') + ' · ' + (x.ra_dung ? 'ra ' + x.ra_dung : 'chưa ra')) : '') +
    o(+x.phat_sinh ? 'Giờ công' : 'Công', bcCongChu(x, x.gio_chuan_ps) || 'Chưa xong ca, chưa tính') +
    (+x.tc_phut ? o('Tăng ca đã duyệt', otcPhut(x.tc_phut) + ', hệ số ' + bcSo(x.tc_he_so)) : '') +
    (x.ps_thang ? o('Tháng ' + String(x.ps_thang.thang || '').slice(5, 7).replace(/^0/, ''), bcSo(x.ps_thang.gio) + '/' + bcSo(x.ps_thang.can) + ' tiếng') : '') + '</div>' +
    (+x.phat_sinh ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.5">Ca phát sinh cộng giờ cả tháng' +
      (x.ps_thang ? ', chuẩn ' + bcSo(x.ps_thang.gio_thang) + ' tiếng' + (+x.ps_thang.thieu > 0 ? ', còn thiếu ' + bcSo(x.ps_thang.thieu) + ' tiếng' : ', đã đủ') : '') +
      '. Về sớm ngày này thì làm bù ngày khác; thiếu cả tháng thì trừ công theo tỉ lệ, dư không cộng.</div>' : '') + '</div>';
  var footer = '';
  if (+x.sua_duoc) {
    var lab = function (t) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:10px 0 4px">' + t + '</div>'; };
    html += '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700">Điều chỉnh giờ</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">Giờ máy chấm vẫn giữ. Nhân viên nhận thông báo, nhật ký lưu tên bạn.</div>' +
      lab('Lý do') + ccHang((x.ly_do_mau || []).map(function (l) { return ccNutChip('data-bccaly="' + h(l) + '"', l, null, st.ly === l, '#0f2b46'); }).join('')) +
      lab('Giờ dùng để tính công') + '<div style="display:flex;flex-direction:row;gap:8px">' +
      '<label style="flex:1"><span style="font-size:13px;color:var(--ui-text-2,#475467)">Giờ vào</span><input class="nt" type="time" data-bccagio="vao" value="' + h(st.vao || '') + '" style="height:48px"></label>' +
      '<label style="flex:1"><span style="font-size:13px;color:var(--ui-text-2,#475467)">Giờ ra</span><input class="nt" type="time" data-bccagio="ra" value="' + h(st.ra || '') + '" style="height:48px"></label></div>' +
      lab('Ghi chú' + (st.ly === 'Khác' ? ' (bắt buộc)' : '')) + '<textarea class="nt" id="bcca_ghi" rows="2" placeholder="Ví dụ: quên chấm ra, quản lý thấy về lúc 17:00">' + h(st.ghi || '') + '</textarea>' +
      (+x.dung_gio_sua ? '' : '<div style="font-size:13px;color:#b54708;margin-top:6px">Cài đặt đang tắt "Dùng giờ quản lý sửa để tính công": giờ sửa chỉ lưu, chưa đổi công.</div>') + '</div>';
    footer = '<button type="button" class="btn" data-bccaluu="1" style="min-height:48px">Lưu điều chỉnh</button>';
  } else if (x.ly_khong_sua) {
    html += '<div class="card" style="padding:12px 16px;font-size:13px;color:var(--ui-text-2,#475467)">' + h(x.ly_khong_sua) + '</div>';
  }
  /* v823 Codex #786 (luật 2b.17): nhật ký chỉ để đọc, nên thu về một dòng đếm, bấm mới mở, và đặt DƯỚI thẻ Điều chỉnh giờ. */
  html += bcNhatKyThe(x.nhat_ky || [], !!bcCa.moNk);
  var k = frame('Chi tiết ca', html + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  var g = k.querySelector('#bcca_ghi');
  if (g) g.oninput = function () { bcCa.sua.ghi = g.value; };
  Array.prototype.forEach.call(k.querySelectorAll('[data-bccagio]'), function (i) { i.oninput = i.onchange = function () { bcCa.sua[i.getAttribute('data-bccagio')] = i.value; }; });
  ccGanBam(k, bcCaBam);
}

/* THUẦN v823: thẻ Nhật ký sửa giờ. Đóng: một dòng đếm kèm lần sửa gần nhất, bấm mới mở. Mở: mọi lần sửa, mới nhất trước. */
function bcNhatKyThe(nk, mo) {
  var phu = 'font-size:13px;color:var(--ui-text-2,#475467)';
  if (!nk.length) return '<div class="card" style="padding:12px 16px;' + phu + '">Nhật ký sửa giờ: chưa sửa lần nào.</div>';
  var dau = bcNhatKyChu(nk[0]).dau;
  var hang = '<div role="button" tabindex="0" data-phim="1" data-bccank="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Nhật ký sửa giờ (' + nk.length + ')</div>' +
    '<div style="' + phu + '">Gần nhất: ' + h(dau) + '</div></div><span style="font-size:13px;font-weight:700;color:#0f2b46">' + (mo ? 'Thu gọn' : 'Xem') + '</span></div>';
  if (!mo) return '<div class="card" style="padding:8px 16px">' + hang + '</div>';
  return '<div class="card" style="padding:8px 16px">' + hang + nk.map(function (n) {
    var c = bcNhatKyChu(n);
    return '<div style="padding:8px 0;border-top:1px solid #f2f4f7"><div style="' + phu + '">' + h(c.dau) + '</div>' +
      '<div style="font-size:14px;font-weight:700">' + h(c.doi) + '</div>' + (c.ly_do ? '<div style="' + phu + ';overflow-wrap:anywhere">Lý do: ' + h(c.ly_do) + '</div>' : '') + '</div>';
  }).join('') + '</div>';
}

/* THUẦN v823: lý do gửi máy chủ, hoặc câu báo thiếu. */
function bcLyDoSua(st) {
  if (!st || !st.ly) return { loi: 'Chọn lý do sửa giờ.' };
  var ghi = String(st.ghi || '').trim();
  if (st.ly === 'Khác' && !ghi) return { loi: 'Lý do Khác: ghi chú rõ vì sao sửa.' };
  return { ly_do: st.ly + (ghi ? ': ' + ghi : '') };
}

async function bcCaBam(e) {
  var t, x = bcCa.kq || {}, st = bcCa.sua || {};
  var g = document.querySelector('#bcca_ghi'); if (g) st.ghi = g.value;
  if ((t = e.target.closest('[data-bccaly]'))) { st.ly = t.getAttribute('data-bccaly'); bcCaVe(); return; }
  if (e.target.closest('[data-bccank]')) { bcCa.moNk = !bcCa.moNk; bcCaVe(); return; }
  if (e.target.closest('[data-bccaluu]')) {
    var l = bcLyDoSua(st);
    if (l.loi) { toast(l.loi, 3000); return; }
    if ((st.vao || '') === (x.vao_dung || '') && (st.ra || '') === (x.ra_dung || '')) { toast('Giờ chưa đổi.', 3000); return; }
    var nut = e.target.closest('[data-bccaluu]'); nut.disabled = true;
    try {
      await api('vagabond.cham_cong.sua_gio', { ma: x.ma, vao: st.vao || '', ra: st.ra || '', ly_do: l.ly_do, ban_luu: x.ban_luu });
      toast('Đã sửa giờ, đã báo nhân viên.', 3000);
      go(scrBcCa, true);
    } catch (er) { nut.disabled = false; toast(errMsg(er), 5000); }
  }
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

/* THUẦN v1258: dòng Nghỉ mỗi tuần của một người, chuẩn tháng lấy từ máy chủ (nghi_tuan_ns.cho_man). */
function bcNghiPhu(n) {
  return (+n.goi_y === 2 ? 'Máy gợi ý 2 ngày: chưa chấm Thứ Bảy, Chủ Nhật nào' : 'Ca phát sinh tháng ' + bcThangChu(n.tu) + ' cần ' + bcSo(n.can[n.so]) + ' tiếng') + '. Chạm để đổi.';
}
function bcThangChu(t) { return +String(t).slice(5) + '/' + String(t).slice(0, 4); }

/* Bảng chọn con của scrBangCong, mở từ dòng Nghỉ mỗi tuần của một người. */
function bcNghiChon(kq, x) {
  var n = x.nghi;
  sheet('Nghỉ mỗi tuần, áp từ tháng ' + bcThangChu(n.tu), [['1', 'Nghỉ 1 ngày', 'Trừ các Chủ Nhật'], ['2', 'Nghỉ 2 ngày', 'Trừ các Thứ Bảy, Chủ Nhật']].map(function (o) {
    return { value: o[0], label: o[1], phu: o[2] + ' · tháng ' + bcThangChu(n.tu) + ' cần ' + bcSo(n.can[o[0]]) + ' tiếng' };
  }), String(n.so), async function (it) {
    try {
      await api('vagabond.nghi_tuan_ns.luu', { nhan_vien: x.nhan_vien, so: it.value, thang: kq.thang });
      toast(x.ho_ten + ': nghỉ ' + it.value + ' ngày một tuần, áp từ tháng ' + bcThangChu(n.tu) + '.', 4000);
      go(scrBangCong, true);
    } catch (er) { toast(errMsg(er), 5500); }
  });
}

async function bcBam(e) {
  var t, kq = bcKq || {};
  if ((t = e.target.closest('[data-bcthang]'))) { bcS.thang = t.getAttribute('data-bcthang'); bcS.loc = bcS.vd ? 'tat_ca' : ''; go(scrBangCong, true); return; }
  if ((t = e.target.closest('[data-bccd]'))) { bcS.che_do = t.getAttribute('data-bccd'); bcS.loc = bcS.ngay = bcS.vd = bcS.ca = ''; go(scrBangCong, true); return; }
  if ((t = e.target.closest('[data-bcngay]'))) { bcS.ngay = t.getAttribute('data-bcngay'); go(scrBangCong, true); return; }
  if (e.target.closest('[data-bcchon]')) {
    var cd = bcS.che_do, nc = await hoiNgay(String(kq.ngay || kq.tu || '').slice(0, 10), cd === 'tuan' ? 'Chọn một ngày trong tuần cần xem' : 'Chọn ngày cần xem');
    if (nc && bcS.che_do === cd && S.stack[S.stack.length - 1] === scrBangCong) { bcS.ngay = nc; go(scrBangCong, true); }
    return;
  }
  if ((t = e.target.closest('[data-bcdiem]'))) { bcS.diem = t.getAttribute('data-bcdiem'); go(scrBangCong, true); return; }
  if ((t = e.target.closest('[data-bcloc]'))) { var v = t.getAttribute('data-bcloc'); bcS.loc = bcS.loc === v && kq.che_do === 'hom_nay' ? '' : v; bcVe(); return; }
  if ((t = e.target.closest('[data-bcbp]'))) { bcS.bp = t.getAttribute('data-bcbp'); bcVe(); return; }
  if ((t = e.target.closest('[data-bcloai]'))) { bcS.loai = t.getAttribute('data-bcloai'); bcVe(); return; }
  if ((t = e.target.closest('[data-bccalam]'))) { bcS.ca = t.getAttribute('data-bccalam'); bcVe(); return; }
  if ((t = e.target.closest('[data-bcvd]'))) { bcS.vd = t.getAttribute('data-bcvd'); bcS.loc = bcS.vd ? 'tat_ca' : ''; bcVe(); return; }
  if ((t = e.target.closest('[data-bcca]'))) {
    var r = (kq.dong || []).filter(function (x) { return x.ma === t.getAttribute('data-bcca'); })[0];
    if (r) bcMoCa(r.ma);
    return;
  }
  if ((t = e.target.closest('[data-bcnguoi]'))) {
    var x = (kq.nguoi || []).filter(function (n) { return n.nhan_vien === t.getAttribute('data-bcnguoi'); })[0];
    if (!x) return;
    var nghi = +kq.ke_toan && x.nghi ? [{ value: '__nghi', label: 'Nghỉ mỗi tuần: ' + x.nghi.so + ' ngày', phu: bcNghiPhu(x.nghi) }] : [];
    sheet(x.ho_ten, nghi.concat(x.dong.map(function (d) {
      return { value: d.ma, label: d.ten_ngay + ' · ' + d.ten_ca + ' · ' + d.chu, phu: [d.vao ? 'vào ' + d.vao : 'chưa vào', d.ra ? 'ra ' + d.ra : 'chưa ra', (d.sua_vao || d.sua_ra) ? 'đã sửa' : '', bcCongChu(d, kq.gio_chuan_ps)].filter(Boolean).join(' · ') };
    })), '', function (it) { if (it.value === '__nghi') bcNghiChon(kq, x); else bcMoCa(it.value); }, x.dong.length > 7);
    return;
  }
  if (e.target.closest('[data-bckhoa]')) {
    var mo = kq.ky && +kq.ky.khoa;
    var can = kq.can_sua != null ? +kq.can_sua : (kq.nguoi || []).filter(function (n) { return n.mau === 'r'; }).length;
    if (!await hoiCo(mo ? 'Mở khoá kỳ công?' : 'Khoá kỳ công tháng ' + String(kq.thang).slice(5) + '?',
      mo ? 'Quản lý sửa được giờ của tháng này trở lại. Khoá lại sau khi sửa thì máy gửi Phòng Nhân sự bản thay thế.' :
        ((can ? 'Còn ' + can + ' người có dòng cần sửa. ' : '') + 'Khoá xong quản lý không sửa giờ tháng này nữa, máy gửi tệp tính lương cho Phòng Nhân sự.'), mo ? 'Mở khoá' : 'Khoá kỳ', !mo && can > 0)) return;
    try { await api('vagabond.cham_cong.khoa_ky', { thang: kq.thang, mo: mo ? 1 : 0 }); go(scrBangCong, true); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if (e.target.closest('[data-bcpnstrang]')) { tnsS.muc = ''; go(scrTrangNs); return; }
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
  if (e.target.closest('[data-bcxuatngay]')) { var lg = bcLocGui(bcS, true); nsXuat('cong_ngay', Object.assign({ ngay: kq.ngay, diem: kq.diem || '', chi: bcDongHien(kq, bcS).map(function (r) { return r.ma; }) }, lg ? { loc: lg } : {})); return; }
  if (e.target.closest('[data-bcxuat]')) {
    try {
      /* v1305: đang lọc thì tệp chỉ gồm người qua bộ lọc, dòng đầu và tên tệp ghi rõ. Cần xem không phải bộ lọc của tệp. */
      var l2 = bcLocGui(bcS), ts = kq.che_do === 'tuan' ? { tuan: kq.tu, diem: kq.diem || '' } : { thang: kq.thang, diem: kq.diem || '' }, ai = l2 ? bcNguoiLoc(kq, bcS) : null;
      if (l2) { ts.loc = JSON.stringify(l2); ts.chi = JSON.stringify(ai.map(function (n) { return n.nhan_vien; })); }
      var x2 = await api('vagabond.cham_cong.xuat', ts);
      bcTaiVe(x2.ten, x2.tep);
      toast('Đã tải ' + x2.ten + (l2 ? '. Tệp chỉ gồm ' + ai.length + ' người đang lọc.' : kq.che_do === 'tuan' || (kq.ky && +kq.ky.khoa) ? '.' : '. Kỳ chưa khoá, dòng đầu tệp có ghi.'), 4000);
    } catch (er) { toast(errMsg(er), 5000); }
  }
}

/* ==================== v944 Trang nhân sự cho Phòng Nhân sự (anh Việt 22/12/2026) ====================
   Phòng Nhân sự có trang web riêng, tự đăng nhập bằng email được cấp, xem nhân sự đúng lúc này. Kế toán
   ở đây: cấp hoặc tắt người xem, xác nhận tài khoản nhận lương mới, xem ai còn thiếu thông tin trước
   khi chốt. Ba phần xem bằng chip. Máy chủ: trang_doi_tac_ns.quan_ly. */
var tnsS = { muc: '', tim: '' }, tnsKq = null;
async function scrTrangNs() {
  frame('Trang nhân sự', ccCho('Đang tải trang nhân sự...'));
  var conMan = vgbManNay(scrTrangNs), kq0;
  try { kq0 = await api('vagabond.trang_doi_tac_ns.quan_ly', {}); }
  catch (e) { if (!conMan()) return; var k0 = frame('Trang nhân sự', ccLoi(errMsg(e), 'data-tnsthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-tnsthu]')) go(scrTrangNs, true); }; return; }
  if (!conMan()) return;
  tnsKq = kq0;
  tnsVe();
}
/* THUẦN: phần mở đầu tiên: có tài khoản chờ thì phần đó, không thì người thiếu, không nữa thì người xem. */
function tnsMuc(kq, muc) { return muc || ((kq.cho || []).length ? 'cho' : (kq.thieu || []).length ? 'thieu' : 'nguoi'); }
/* THUẦN: các dòng của phần Ai trên trang; tìm theo tên hay bộ phận, không cần gõ dấu. */
function tnsHangNguoi(ds, tim) {
  var bo = function (s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd'); }, q = bo(tim).trim();
  var ra = (ds || []).filter(function (x) { return !q || bo(x.ho_ten + ' ' + x.bo_phan).indexOf(q) >= 0; });
  if (!ra.length) return '<div class="emp"><div>Không có ai khớp ô tìm.</div></div>';
  return ra.map(function (x, i) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
      h(x.bo_phan || 'Chưa có bộ phận') + '</div><div style="margin-top:6px">' + ccChip(+x.hien ? 'Có trên trang' : 'Đang ẩn', +x.hien ? 'g' : 'x') + '</div></div>' +
      '<button type="button" class="btn gh" data-tnshien="' + h(x.ma) + '" data-bat="' + (+x.hien ? 0 : 1) + '" style="margin:0;width:auto;min-height:44px;padding:0 16px">' + (+x.hien ? 'Ẩn' : 'Hiện') + '</button></div>';
  }).join('');
}
function tnsVe() {
  var kq = tnsKq || {}, muc = tnsMuc(kq, tnsS.muc), cho = kq.cho || [], thieu = kq.thieu || [], ds = kq.ds || [];
  var html = '<div class="card" style="padding:14px 16px"><div style="font-size:13px;color:var(--ui-text-2,#475467)">Link gửi Phòng Nhân sự</div><div style="font-size:15px;font-weight:700;overflow-wrap:anywhere;margin-top:2px">' + h(String(kq.link || '').replace('https://', '')) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.5">Hồ sơ đổi là trang tự đổi theo. Người xem đăng nhập bằng email được cấp, mã gửi về đúng email đó.</div>' +
    '<button type="button" class="btn gh" data-tnschep="1" style="margin:10px 0 0;min-height:48px">Chép link</button></div>' +
    '<div class="card" style="padding:12px;display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + [['cho', 'Chờ xác nhận', cho.length], ['thieu', 'Còn thiếu', thieu.length], ['nguoi', 'Người xem', ds.filter(function (x) { return +x.hoat_dong; }).length], ['ai', 'Ai trên trang', (kq.nguoi || []).filter(function (x) { return +x.hien; }).length]]
      .map(function (x) { return ccNutChip('data-tnsmuc="' + x[0] + '"', x[1], x[2], muc === x[0], '#0f2b46'); }).join('') + '</div>';
  var rong = function (t) { return '<div class="emp"><div>' + t + '</div></div>'; };
  if (muc === 'cho') {
    html += cho.length ? cho.map(function (x) {
      return '<div class="card" style="padding:14px 16px"><div style="font-size:15px;font-weight:700">' + h(x.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;overflow-wrap:anywhere">Đang dùng: ' + h(x.cu || 'chưa có') + '</div>' +
        '<div style="font-size:15px;font-weight:700;margin-top:8px;overflow-wrap:anywhere">' + h(x.ngan_hang) + '<br>' + h(x.so_tai_khoan) + '<br>' + h(x.chu_tai_khoan) + '</div>' +
        (x.luu_y ? '<div style="font-size:13px;color:#b42318;margin-top:6px;line-height:1.5">' + h(x.luu_y) + '</div>' : '') +
        '<div style="display:flex;flex-direction:row;gap:8px;margin-top:12px"><button type="button" class="btn gh" data-tnskhong="' + h(x.ma) + '" style="margin:0;flex:1;min-height:48px">Không xác nhận</button><button type="button" class="btn" data-tnsco="' + h(x.ma) + '" style="margin:0;flex:1;min-height:48px">Xác nhận</button></div></div>';
    }).join('') : rong('Không có tài khoản nhận lương nào chờ xác nhận.');
  } else if (muc === 'thieu') {
    html += thieu.length ? '<div class="card" style="padding:0 16px">' + thieu.map(function (x, i) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' +
        h([x.bo_phan, 'thiếu ' + (x.thieu || []).join(', ')].filter(Boolean).join(' · ')) + '</div></div>' + ccChip('Còn thiếu', 'r') + '</div>';
    }).join('') + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">Nhân viên tự điền ở Hồ sơ nhân sự. Lương thì đề xuất ở Biến động nhân sự.</div>' : rong('Mọi người đã đủ thông tin.');
  } else if (muc === 'ai') {
    html += '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 10px;line-height:1.5">Ẩn người không thuộc bảng lương của Phòng Nhân sự. Người đang ẩn vắng ở cả trang lẫn tệp tính lương. Bộ phận Giám đốc ẩn sẵn.</div>' +
      '<div style="padding:0 16px 12px"><input class="tin" id="tnsTim" type="search" autocomplete="off" placeholder="Tìm tên, bộ phận" value="' + h(tnsS.tim) + '" style="min-height:48px"></div>' +
      '<div class="card" id="tnsAi" style="padding:0 16px">' + tnsHangNguoi(kq.nguoi, tnsS.tim) + '</div>';
  } else {
    html += (ds.length ? '<div class="card" style="padding:0 16px">' + ds.map(function (x, i) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten || x.email) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' +
        h(x.email + (x.lan_cuoi ? ' · vào lần cuối ' + x.lan_cuoi.slice(8, 10) + '/' + x.lan_cuoi.slice(5, 7) + ' ' + x.lan_cuoi.slice(11) : ' · chưa vào lần nào')) + '</div><div style="margin-top:6px">' + ccChip(+x.hoat_dong ? 'Đang được xem' : 'Đã tắt', +x.hoat_dong ? 'g' : 'x') + '</div></div>' +
        '<button type="button" class="btn gh" data-tnsbat="' + h(x.ma) + '" data-bat="' + (+x.hoat_dong ? 0 : 1) + '" style="margin:0;width:auto;min-height:44px;padding:0 16px">' + (+x.hoat_dong ? 'Tắt' : 'Mở lại') + '</button></div>';
    }).join('') + '</div>' : rong('Chưa cấp cho ai. Bấm Cấp người xem và ghi email của Phòng Nhân sự.'));
  }
  var k = frame('Trang nhân sự', html + '<div style="height:20px"></div>', { footer: '<button type="button" class="btn" data-tnscap="1" style="margin:0;min-height:48px">Cấp người xem</button>' });
  hsGanBam(k, tnsBam);
  var o = k.querySelector ? k.querySelector('#tnsTim') : null;
  if (o) o.oninput = function () { tnsS.tim = o.value; var d = k.querySelector('#tnsAi'); if (d) d.innerHTML = tnsHangNguoi((tnsKq || {}).nguoi, tnsS.tim); };
}
async function tnsGoi(ham, du, xong) {
  busy(true);
  try { await api(ham, du); tnsKq = await api('vagabond.trang_doi_tac_ns.quan_ly', {}); busy(false); toast(xong, 3500); tnsVe(); }
  catch (e) { busy(false); toast(errMsg(e), 5500); }
}
async function tnsBam(e) {
  var t, kq = tnsKq || {};
  if ((t = e.target.closest('[data-tnsmuc]'))) { tnsS.muc = t.getAttribute('data-tnsmuc'); tnsVe(); return; }
  if (e.target.closest('[data-tnschep]')) {
    try { await navigator.clipboard.writeText(kq.link); toast('Đã chép link.', 2500); } catch (er) { toast(kq.link, 6000); }
    return;
  }
  if (e.target.closest('[data-tnscap]')) {
    var em = await hoiChu('Cấp người xem', 'Email công ty của người ở Phòng Nhân sự. Người này xem được lương, căn cước của mọi người có trên trang.', '', { kieu: 'email', bat_buoc: 1, goi_y: 'ten@congty.com', nut: 'Tiếp' });
    if (!em) return;
    var ten = await hoiChu('Tên người xem', h(em), '', { bat_buoc: 1, nut: 'Cấp quyền xem' });
    if (!ten) return;
    tnsS.muc = 'nguoi';
    return tnsGoi('vagabond.trang_doi_tac_ns.cap', { email: em, ten: ten }, 'Đã cấp. Gửi link cho người đó để đăng nhập.');
  }
  if ((t = e.target.closest('[data-tnsbat]'))) {
    var bat = +t.getAttribute('data-bat');
    if (!bat && !await hoiCo('Tắt người xem này?', 'Người này bị đăng xuất ngay và không xem được nữa.', 'Tắt', true)) return;
    return tnsGoi('vagabond.trang_doi_tac_ns.bat_tat', { ma: t.getAttribute('data-tnsbat'), hoat_dong: bat }, bat ? 'Đã mở lại.' : 'Đã tắt.');
  }
  if ((t = e.target.closest('[data-tnshien]'))) {
    var hien = +t.getAttribute('data-bat');
    return tnsGoi('vagabond.trang_doi_tac_ns.hien_nguoi', { ma: t.getAttribute('data-tnshien'), hien: hien }, hien ? 'Đã đưa lên trang.' : 'Đã ẩn khỏi trang.');
  }
  if ((t = e.target.closest('[data-tnsco]'))) {
    var x = (kq.cho || []).filter(function (r) { return r.ma === t.getAttribute('data-tnsco'); })[0];
    if (!x || !await hoiCo('Xác nhận tài khoản của ' + x.ho_ten + '?', 'Lương chuyển vào ' + x.ngan_hang + ', số ' + x.so_tai_khoan + '.' + (x.luu_y ? ' ' + x.luu_y : ''), 'Xác nhận')) return;
    return tnsGoi('vagabond.lich_su_ns.xu_ly_tai_khoan', { ma: x.ma, dong_y: 1 }, 'Đã xác nhận.');
  }
  if ((t = e.target.closest('[data-tnskhong]'))) {
    var ma = t.getAttribute('data-tnskhong');
    var ly = await hoiChu('Không xác nhận', 'Lý do để nhân viên biết sửa gì.', '', { bat_buoc: 1, nhieu_dong: 1, nut: 'Gửi lại nhân viên' });
    if (!ly) return;
    return tnsGoi('vagabond.lich_su_ns.xu_ly_tai_khoan', { ma: ma, dong_y: 0, ly_do: ly }, 'Đã báo lại nhân viên.');
  }
}
