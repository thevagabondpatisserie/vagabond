/* ==================== v701 Hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b) ====

Anh Việt 28/11/2026 (PR #628, tài liệu nhân sự mục 8.1, ảnh ob4 và ob5 anh duyệt):
Phòng Nhân sự duyệt onboard thì người mới nhận email và việc "Hoàn thiện hồ sơ nhân
sự"; điền 5 phần, tải ảnh căn cước hai mặt (máy tự nén, tự đặt tên), bấm Gửi duyệt;
Phòng Nhân sự duyệt hoặc trả lại đúng phần cần sửa.

Mọi luật bước, quyền xem giấy tờ, đặt tên tệp nằm ở máy chủ (vagabond/ho_so_nhan_su.py).
Màn này chỉ vẽ theo `quyen`, `phan` máy chủ trả về. Không lưu bản nháp trên máy: hồ sơ
có số căn cước, số tài khoản; máy ở quầy dùng chung, nên mỗi phần lưu thẳng lên máy chủ
(Lưu phần này), và trước khi tải tệp màn tự lưu phần đang sửa. */

/* Màu chữ theo bộ màu trạng thái của giao diện mới (--ui-xong, --ui-cho, --ui-loi, --ui-huy);
   giá trị dự phòng là màu cũ, giao diện cũ giữ nguyên. Màu luôn đi kèm chữ. */
var HS_MAU = { r: ['#fee4e2', 'var(--ui-loi,#b42318)'], y: ['#fef3c7', 'var(--ui-cho,#92400e)'], g: ['#dcfce7', 'var(--ui-xong,#166534)'], x: ['#f2f4f7', 'var(--ui-huy,#475467)'] };
/* Nhãn trạng thái từng phần (máy chủ tính ở ho_so_nhan_su.tinh_phan). */
var HS_PHAN_NHAN = {
  xong: ['Xong', 'g'], han: ['Bổ sung sau', 'y'], dang: ['Đang điền', 'y'], chua: ['Chưa điền', 'r'], co: ['Đã điền', 'g'], tuy_chon: ['Không bắt buộc', 'x']
};
var hsKq = null;

function hsChip(chu, mau) {
  var m = HS_MAU[mau] || HS_MAU.y;
  return '<span data-hschip="' + h(mau) + '" style="display:inline-block;background:' + m[0] + ';color:' + m[1] +
    ';border-radius:var(--ui-r-999,999px);padding:4px 12px;font-size:13px;font-weight:700;white-space:nowrap">' + h(chu) + '</span>';
}
/* v943: câu nói số mục bổ sung sau kèm hạn (máy chủ tính ở ho_so_nhan_su.nhac_bo_sung). */
function hsCauHan(n, dau) { return dau + (n.han ? ', hạn ' + hsDmy(n.han) : '') + '.'; }
function hsDmy(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? m[3] + '/' + m[2] + '/' + m[1] : '';
}
/* THUẦN: cỡ ảnh sau khi nén, cùng luật ho_so_nhan_su.kich_thuoc_nen. */
function hsCoNen(rong, cao, canhDai) {
  var lon = Math.max(rong, cao);
  if (lon <= canhDai || lon <= 0) return [rong, cao];
  var t = canhDai / lon;
  return [Math.max(1, Math.round(rong * t)), Math.max(1, Math.round(cao * t))];
}
/* THUẦN: khe tệp thuộc phần nào, cùng luật ho_so_nhan_su.khe_hop_le. */
function hsPhanCuaKhe(khe) {
  if (khe === 'cccd_1' || khe === 'cccd_2') return 'cccd';
  if (['bang_thpt', 'syll', 'kham_sk'].indexOf(khe) >= 0 || /^(bang|chung_chi)_[1-9][0-9]?$/.test(khe)) return 'hoc_van';
  return '';
}

async function scrHsns(ma) {
  var td = 'Hồ sơ nhân sự';
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang mở hồ sơ nhân sự...</div></div>');
  var kq;
  try { kq = ma ? await api('vagabond.ho_so_nhan_su.xem', { ma: ma }) : await api('vagabond.ho_so_nhan_su.cua_toi', {}); }
  catch (e) {
    frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-hsthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>')
      .addEventListener('click', function (ev) { if (ev.target.closest('[data-hsthu]')) go(function () { return scrHsns(ma); }, true); });
    return;
  }
  if (kq.khong_co) {
    frame(td, '<div class="emp"><div class="e1">🪪</div><div>Bạn chưa có hồ sơ nhân sự cần điền.</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px;line-height:1.5">Hồ sơ được tạo khi Phòng Nhân sự duyệt onboard của bạn. Hệ thống gửi email và việc vào Việc cần làm.</div></div>');
    return;
  }
  hsVe(kq);
}

function hsTraVe(moi, xong) {
  busy(false);
  if (moi && +moi.xung_dot) toast('Hồ sơ vừa được cập nhật ở máy khác. Đã mở bản mới nhất.', 4500);
  else if (moi && +moi.da_xu_ly) toast('Hồ sơ đã được xử lý trước đó.', 4000);
  else if (xong) toast(xong, 3500);
}

/* v787: thẻ Máy kiểm hồ sơ (số căn cước khớp năm sinh, giới tính; trùng số; ngày cấp; chủ tài
   khoản; ảnh tối, mờ, nhỏ). Lỗi chặn Gửi duyệt, lưu ý chỉ nhắc. Người điền và người duyệt cùng thấy.
   Codex #737: khối chỉ đọc nên mặc định thu về một dòng đếm số, bấm mới mở danh sách (luật 17). */
var hsTkMo = false;
function hsTuKiemHtml(tk) {
  if (!tk || tk.tt === 'chua_du') return '';
  var loi = tk.loi || [], cb = tk.canh_bao || [];
  var nhan = loi.length ? ['Cần sửa ' + loi.length + ' chỗ', 'r'] : (cb.length ? ['Lưu ý ' + cb.length + ' chỗ', 'y'] : ['Đạt', 'g']);
  var co = loi.length + cb.length;
  var dau = '<div' + (co ? ' role="button" tabindex="0" data-phim="1" data-hstkmo="1" aria-expanded="' + hsTkMo + '"' : '') +
    ' style="display:flex;flex-direction:row;align-items:center;gap:8px;flex-wrap:wrap;min-height:44px' + (co ? ';cursor:pointer' : '') + '">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Máy kiểm hồ sơ</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' +
    h(co ? [loi.length ? loi.length + ' chỗ cần sửa' : '', cb.length ? cb.length + ' lưu ý' : ''].filter(Boolean).join(', ') + (hsTkMo ? '. Bấm để thu gọn.' : '. Bấm để xem.')
      : 'Số căn cước khớp ngày sinh và giới tính, ảnh căn cước đọc được.') + '</div></div>' +
    hsChip(nhan[0], nhan[1]) + (co ? '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px;display:inline-block' + (hsTkMo ? ';transform:rotate(90deg)' : '') + '">›</span>' : '') + '</div>';
  return '<div class="card" data-hstukiem="' + h(tk.tt) + '" style="padding:8px 16px">' + dau + (hsTkMo && co ? hsTkDong(loi, cb) : '') + '</div>';
}
/* Dòng chi tiết: chấm đỏ là lỗi, chấm vàng là lưu ý (màu luôn kèm chữ). */
function hsTkDong(loi, cb, boGhi) {
  var dong = function (x, mau) {
    return '<div style="display:flex;flex-direction:row;gap:8px;align-items:flex-start;padding:8px 0;border-top:1px solid #f2f4f7">' +
      '<span style="flex:none;width:10px;height:10px;border-radius:50%;margin-top:5px;background:' + mau + '"></span>' +
      '<div style="font-size:13px;line-height:1.5;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x) + '</div></div>';
  };
  return loi.map(function (x) { return dong(x, '#d92d20'); }).join('') + cb.map(function (x) { return dong(x, '#f79009'); }).join('') +
    (loi.length && !boGhi ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0;line-height:1.5">Sửa các chỗ chấm đỏ thì mới gửi duyệt được. Chấm vàng là lưu ý, vẫn gửi được.</div>' : '');
}
/* THUẦN: câu máy kiểm thuộc phần k (máy chủ gắn phần cho từng câu ở tu_kiem.muc). */
function hsTkCuaPhan(tk, k) {
  var muc = ((tk && tk.muc) || []).filter(function (m) { return (m.phan || []).indexOf(k) >= 0; });
  return { loi: muc.filter(function (m) { return +m.loi; }).map(function (m) { return m.chu; }), cb: muc.filter(function (m) { return !+m.loi; }).map(function (m) { return m.chu; }) };
}

/* v889: thẻ Tài sản đang giữ (tai_san_ban_giao.cua_nhan_vien). Bấm dòng mở chi tiết máy; dòng chờ
   nhận của chính chủ mở màn Nhận tài sản. Chưa từng giữ gì thì không vẽ thẻ. */
function hsTaiSanHtml(ts, laChu) {
  if (!ts) return '';
  var dang = ts.dang_giu || [], cho = ts.cho_nhan || [], tra = ts.da_tra || [];
  if (!dang.length && !cho.length && !tra.length) return '';
  var dong = function (r, attr, chu, mau, phu) {
    return '<div role="button" tabindex="0" data-phim="1" ' + attr + ' style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;padding:10px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ten_may) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:3px;overflow-wrap:anywhere">' + h(phu) + '</div></div>' +
      hsChip(chu, mau) + '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
  };
  var b = '<div class="card" data-hstaisan="1" style="padding:8px 16px"><div style="display:flex;align-items:center;gap:8px;min-height:40px">' +
    '<div style="flex:1;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Tài sản đang giữ</div>' +
    (+ts.tong_gia_tri ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">tổng ' + money(ts.tong_gia_tri) + ' đ</div>' : '') + '</div>';
  b += cho.map(function (r) {
    return dong(r, laChu ? 'data-hstsnhan="' + h(r.ma) + '"' : 'data-hsts="' + h(r.may) + '"', 'Chờ nhận', 'y',
      (laChu ? 'Bấm để kiểm món và nhận' : 'Chưa bấm nhận') + (r.ten_nguoi_giao ? ' · ' + r.ten_nguoi_giao + ' giao' : ''));
  }).join('');
  b += dang.map(function (r) {
    return dong(r, 'data-hsts="' + h(r.may) + '"', 'Đang giữ', 'g',
      ['nhận ' + tsNgay(r.nhan_luc), r.han_tra ? 'hạn trả ' + dmy(r.han_tra) : '', +r.gia_tri ? money(r.gia_tri) + ' đ' : ''].filter(Boolean).join(' · '));
  }).join('');
  if (!dang.length && !cho.length) b += '<div style="font-size:13px;color:var(--ui-text-2,#475467);padding:8px 0;border-top:1px solid #f2f4f7">Không còn giữ tài sản nào.</div>';
  if (tra.length) b += tra.slice(0, 3).map(function (r) {
    return dong(r, 'data-hsts="' + h(r.may) + '"', r.tt, r.mau === 'r' ? 'r' : 'x', r.tra_luc ? 'trả ' + tsNgay(r.tra_luc) : '');
  }).join('');
  return b + '</div>';
}

/* Phiếu phạt của tôi ở Hồ sơ nhân sự (v1273, phieu_phat_ns.cua_nguoi). Chưa có phiếu nào thì không vẽ.
   Phiếu chưa xem nằm đầu màn, tối đa hai; phiếu còn lại thu về một dòng đếm số dưới phần hồ sơ, mở mỗi lần 10. */
function ppLaMoi(r) { return r.tt === 'Đã duyệt' && !+r.da_xem; }
function ppCuaToiDong(r) {
  var huy = r.tt === 'Đã huỷ';
  return '<div style="padding:12px 0;border-top:1px solid #f2f4f7"><div style="display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;overflow-wrap:anywhere">' + h(r.loi) + '</div>' +
    hsChip(huy ? 'Đã huỷ' : (r.y_kien ? 'Đã gửi ý kiến' : (+r.da_xem ? 'Đã xem' : 'Chưa xem')), huy ? 'x' : (+r.da_xem ? 'g' : 'y')) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin-top:2px;overflow-wrap:anywhere">Ngày ' + hsDmy(r.ngay) + '. ' + h(r.mo_ta) + '</div>' +
    (r.huy_vi ? '<div style="font-size:13px;margin-top:4px;overflow-wrap:anywhere">Lý do huỷ: ' + h(r.huy_vi) + '</div>' : '') +
    (r.y_kien ? '<div style="font-size:13px;margin-top:4px;overflow-wrap:anywhere">Ý kiến của bạn: ' + h(r.y_kien) + '</div>' : '') +
    (huy ? '' : '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + (+r.da_xem ? '' : '<button type="button" class="btn gh" data-ppxem="' + h(r.ma) + '" style="margin:0;flex:1 1 0;min-height:44px">Đã xem</button>') +
      '<button type="button" class="btn gh" data-ppykien="' + h(r.ma) + '" style="margin:0;flex:1 1 0;min-height:44px">' + (r.y_kien ? 'Sửa ý kiến' : 'Gửi ý kiến') + '</button></div>') + '</div>';
}
function ppCuaToiHtml(ds) {
  var moi = (ds || []).filter(ppLaMoi);
  if (!moi.length) return '';
  return '<div class="card" data-ppcuatoi="1" style="padding:12px 16px"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Phiếu phạt của tôi</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin:2px 0 8px">Chỉ ghi lỗi để đánh giá. Không trừ tiền, không trừ phép.</div>' + moi.slice(0, 2).map(ppCuaToiDong).join('') +
    (moi.length > 2 ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);padding-top:10px;border-top:1px solid #f2f4f7">Còn ' + (moi.length - 2) + ' phiếu chưa xem, bấm Đã xem để tới phiếu kế tiếp.</div>' : '') + '</div>';
}
/* mo: số phiếu cũ đang mở ra, 0 là thu gọn. */
function ppLichSuHtml(ds, mo) {
  var cu = (ds || []).filter(function (r) { return !ppLaMoi(r); }), con = cu.length - (mo || 0);
  if (!cu.length) return '';
  return '<div class="card" data-pplichsu="1" style="padding:4px 16px"><div role="button" tabindex="0" data-phim="1" data-ppls="' + (mo ? 0 : 10) + '" aria-expanded="' + (mo ? 'true' : 'false') + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Phiếu phạt đã xem, đã huỷ</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + cu.length + ' phiếu. ' + (mo ? 'Chạm để thu gọn' : 'Chạm để xem lại hoặc gửi ý kiến') + '</div></div>' +
    '<span aria-hidden="true" style="color:var(--ui-text-3,#98a2b3);font-size:20px' + (mo ? ';transform:rotate(90deg)' : '') + '">›</span></div>' +
    (mo ? cu.slice(0, mo).map(ppCuaToiDong).join('') + (con > 0 ? '<button type="button" class="btn gh" data-ppls="' + (mo + 10) + '" style="margin:4px 0 12px;min-height:44px">Xem thêm, còn ' + con + ' phiếu</button>' : '') : '') + '</div>';
}
/* Trả true khi cú bấm thuộc thẻ này. */
async function ppCuaToiBam(e, kq) {
  var t = e.target.closest('[data-ppxem]'), y = e.target.closest('[data-ppykien]'), yk = '';
  var ls = e.target.closest('[data-ppls]');
  if (ls) { kq.pp_mo = +ls.getAttribute('data-ppls') || 0; hsVe(kq); return true; }
  if (!t && !y) return false;
  var ma = (t || y).getAttribute(t ? 'data-ppxem' : 'data-ppykien'), r = (kq.phieu_phat || []).filter(function (x) { return x.ma === ma; })[0];
  if (!r) return true;
  if (y) {
    yk = await hoiChu('Ý kiến về phiếu', 'Người lập phiếu, Kế toán và giám đốc đọc được', r.y_kien, { nhieu_dong: 1 });
    if (yk == null) return true;
    if (!String(yk).trim()) { toast('Ghi ý kiến trước khi gửi.', 3000); return true; }
  }
  busy(true);
  try { kq.phieu_phat = (await api('vagabond.phieu_phat_ns.phan_hoi', { ma: ma, y_kien: yk, ban_luu: r.ban_luu })).phieu; busy(false); toast(y ? 'Đã gửi ý kiến.' : 'Đã ghi nhận bạn đã xem.', 3000); hsVe(kq); }
  catch (er) { busy(false); toast(errMsg(er), 5000); }
  return true;
}

function hsVe(kq) {
  hsKq = kq;
  var tt = kq.trang_thai, q = kq.quyen || {};
  var ndc = kq.nguoi_duyet_chu || 'Phòng Nhân sự';
  var nhan = kq.nhan || ['Chưa gửi', 'y'];
  var dau = '<div class="card" style="padding:16px;display:flex;flex-direction:row;gap:12px;align-items:center">' +
    '<div style="width:46px;height:46px;border-radius:50%;background:#e0f2fe;color:#075985;display:flex;align-items:center;justify-content:center;font-weight:700;flex:none">' +
    h(String(kq.ho_ten || kq.sdt || '?').trim().split(/\s+/).slice(-2).map(function (x) { return x.charAt(0); }).join('').toUpperCase()) + '</div>' +
    '<div style="flex:1;min-width:0"><div style="font-size:17px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(kq.ho_ten || 'Người mới ' + (kq.sdt || '')) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h([kq.ten_bo_phan, kq.ngay_bat_dau ? 'đi làm ' + hsDmy(kq.ngay_bat_dau) : ''].filter(Boolean).join(' · ')) + '</div>' +
    '<div style="margin-top:8px;display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + hsChip(nhan[0], nhan[1]) +
    hsChip(hsSoPhan(kq).xong + ' / ' + hsSoPhan(kq).tong + ' phần', hsSoPhan(kq).xong >= hsSoPhan(kq).tong ? 'g' : 'y') +
    (kq.email_tt === 'loi' ? hsChip('Email mời chưa gửi được', 'r') : '') + '</div></div></div>';
  /* v943: cảnh báo quá hạn của chính nhân viên, cùng câu với thẻ ở màn Chấm công. */
  if (+kq.la_chu && tt !== 'Chờ duyệt' && kq.nhac && kq.nhac.canh_bao) {
    dau += '<div class="card" data-hscanhbao="1" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca;font-size:14px;font-weight:700;color:var(--ui-loi,#b42318);line-height:1.45">⚠️ ' + h(kq.nhac.canh_bao) + '</div>';
  }
  if (tt === 'Trả lại' && kq.ly_do_tra_lai) {
    dau += '<div class="card" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca"><div style="font-size:13px;color:#b42318;font-weight:700">' + h(ndc) + ' trả lại, cần sửa phần có nhãn đỏ</div>' +
      '<div style="font-size:15px;color:var(--ui-ink,#101828);margin-top:4px;white-space:pre-line">' + h(kq.ly_do_tra_lai) + '</div></div>';
  }
  /* v702: kết quả thử việc của chính người này, khi đã gửi Phòng Nhân sự (không điểm, lương). */
  if (kq.thu_viec) {
    var datTv = kq.thu_viec.ket_qua === 'Đạt';
    dau += '<div class="card" data-hstv="1" style="padding:12px 16px;border:1.5px solid ' + (datTv ? '#abefc6;background:#ecfdf3' : '#eaecf0;background:#f9fafb') + '">' +
      '<div style="font-size:15px;font-weight:700;color:' + (datTv ? '#166534' : 'var(--ui-ink,#101828)') + '">Kết quả thử việc: ' + h(kq.thu_viec.ket_qua) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#344054);line-height:1.55;margin-top:4px">' + h(kq.thu_viec.cau) + '</div></div>';
  }
  /* Lời đồng ý: người mới đọc và bấm trước khi tải giấy tờ (lưu giờ và phiên bản). */
  if (+kq.la_chu && !+kq.da_dong_y && q.luu) {
    dau += '<div class="card" style="padding:12px 16px;border:1.5px solid #fde68a;background:#fffbeb">' +
      '<div style="font-size:15px;font-weight:700;color:#92400e">Đồng ý cho dùng thông tin hồ sơ</div>' +
      '<div data-hsloidy="1" style="font-size:13px;color:var(--ui-text-2,#344054);line-height:1.55;margin-top:8px">' + h(kq.loi_dong_y) + '</div>' +
      '<button type="button" class="btn" data-hsdy="1" style="margin:12px 0 0;min-height:48px">Tôi đã đọc và đồng ý</button></div>';
  }
  var dong = (kq.phan || []).filter(function (p) { return p.tt !== 'an'; }).map(function (p) {
    var pLai = p.tai_lai || [];
    var n = +p.bi_tra ? ['Cần sửa', 'r'] : pLai.length ? ['Cần tải lại', 'r'] : (HS_PHAN_NHAN[p.tt] || ['Chưa điền', 'r']);
    var pThieu = p.tt !== 'chua' ? (p.thieu || []) : [], pHan = p.thieu_han || [];
    var phu = [pLai.length ? 'Cần tải lại: ' + pLai.join(', ') : '', pThieu.length ? 'Còn thiếu: ' + pThieu.join(', ').toLowerCase() : '', pHan.length ? 'Bổ sung trong 30 ngày: ' + pHan.join(', ').toLowerCase() : ''].filter(Boolean).join('. ') || p.mo;
    return '<div role="button" tabindex="0" data-phim="1" data-hsphan="' + h(p.k) + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;padding:12px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(p.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;overflow-wrap:anywhere">' + h(phu) + '</div></div>' +
      hsChip(n[0], n[1]) + '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
  }).join('');
  var than = '<div class="card" style="padding:4px 16px">' + hsCongViecDong(kq) + dong + '</div>' + (tt !== 'Đã duyệt' ? hsTuKiemHtml(kq.tu_kiem) : '');
  than = ppCuaToiHtml(kq.phieu_phat) + hsTuSuaHtml(kq) + than + hsTaiSanHtml(kq.tai_san, +kq.la_chu) + ppLichSuHtml(kq.phieu_phat, kq.pp_mo);
  var ghiChu = '';
  var nut = [];
  var nutPhu = function (attr, chu) { return '<button type="button" class="btn gh" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px">' + chu + '</button>'; };
  var nutChinh = function (attr, chu, tat) { return '<button type="button" class="btn" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px' + (tat ? ';opacity:.55' : '') + '">' + chu + '</button>'; };
  if (+kq.la_chu && q.gui) {
    var thieu = kq.thieu || [];
    var loiMay = (kq.tu_kiem && kq.tu_kiem.loi) || [];
    nut.push(nutChinh('data-hsgui="1"', tt === 'Trả lại' ? 'Gửi lại sau khi sửa' : 'Gửi duyệt', thieu.length || loiMay.length));
    ghiChu = thieu.length ? 'Điền đủ phần bắt buộc thì nút Gửi duyệt sáng lên. Còn thiếu: ' + thieu.slice(0, 4).join('; ') + (thieu.length > 4 ? '; và ' + (thieu.length - 4) + ' mục khác' : '') + '.'
      : (loiMay.length ? 'Đã đủ mục, còn chỗ máy kiểm báo cần sửa ở thẻ Máy kiểm hồ sơ.' : 'Đã đủ. Bấm Gửi duyệt để ' + ndc + ' xem hồ sơ.');
    if (!thieu.length && kq.nhac) ghiChu += ' ' + hsCauHan(kq.nhac, 'Còn ' + kq.nhac.so + ' mục bổ sung sau, không cần chờ đủ mới gửi');
  } else if (tt === 'Chờ duyệt' && +kq.duyet_duoc) {
    nut.push(nutPhu('data-hstra="1"', 'Trả lại'));
    nut.push(nutChinh('data-hsduyet="1"', 'Duyệt hồ sơ'));
    ghiChu = 'Duyệt xong hồ sơ khoá lại và hệ thống tạo hồ sơ Nhân viên. Trả lại thì chọn đúng phần cần sửa.' + (kq.nhac ? ' ' + hsCauHan(kq.nhac, 'Nhân viên còn ' + kq.nhac.so + ' mục được bổ sung sau khi duyệt') : '');
  } else if (tt === 'Chờ duyệt') {
    ghiChu = 'Hồ sơ đang chờ ' + ndc + ' duyệt.' + (kq.nhac ? ' Duyệt xong thì bổ sung tiếp ' + kq.nhac.so + ' mục còn thiếu.' : '');
  } else if (tt === 'Đã duyệt' && +kq.bo_sung) {
    /* v793, Codex #741: duyệt thay theo iPOS khi chưa tự gửi: chính chủ bổ sung mục còn thiếu. */
    var thieuBs = (kq.nhac || {}).thieu || kq.thieu || [];
    ghiChu = (kq.nguon === 'iPOS HRM' ? 'Hồ sơ đã duyệt theo thông tin iPOS.' : 'Hồ sơ đã duyệt.') + ' Bổ sung mục còn thiếu: ' + thieuBs.slice(0, 4).join('; ') + (thieuBs.length > 4 ? '; và ' + (thieuBs.length - 4) + ' mục khác' : '') +
      (kq.nhac && kq.nhac.han ? ', hạn ' + hsDmy(kq.nhac.han) + ' (' + kq.nhac.chu.toLowerCase() + ')' : '') + '. Ngày sinh, căn cước đã có thì không sửa được, cần đổi thì báo Kế toán. Tệp vừa tải nhầm thì tự tải lại được trong 24 giờ.';
  } else if (tt === 'Đã duyệt' && kq.nhac) {
    ghiChu = hsCauHan(kq.nhac, 'Hồ sơ đã duyệt, nhân viên còn ' + kq.nhac.so + ' mục cần bổ sung');
  } else if (tt === 'Đã duyệt') {
    ghiChu = +kq.tu_sua ? 'Hồ sơ đã duyệt. Cần đổi họ tên, ngày sinh, căn cước thì báo Kế toán.' : 'Hồ sơ đã duyệt và đã khoá.';
  }
  if (kq.email_tt === 'loi' && +kq.duyet_duoc && tt !== 'Đã duyệt') {
    than += '<div style="margin:8px 16px"><button type="button" class="btn gh" data-hsmoi="1" style="margin:0;min-height:48px">Gửi lại email mời</button></div>';
  }
  var nk = kq.nhat_ky || [];
  var nkHtml = nk.length ? '<div class="card" style="padding:8px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin:4px 0">NHẬT KÝ</div>' +
    nk.slice(0, 3).map(function (x) {
      return '<div style="font-size:13px;color:var(--ui-text-2,#344054);padding:8px 0;border-top:1px solid #f2f4f7;overflow-wrap:anywhere">' +
        h([x.luc ? hsDmy(x.luc) + ' ' + String(x.luc).slice(11, 16) : '', x.nguoi, x.viec].filter(Boolean).join(' · ')) +
        (x.ghi_chu ? '<div style="color:var(--ui-text-3,#667085)">' + h(x.ghi_chu) + '</div>' : '') + '</div>';
    }).join('') + '</div>' : '';
  var html = dau + than + (ghiChu ? '<div data-hsghichu="1" style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">' + h(ghiChu) + '</div>' : '') +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 12px;line-height:1.5">Chỉ bạn, Kế toán, giám đốc và Phòng Nhân sự xem được giấy tờ trong hồ sơ này.</div>' + nkHtml +
    '<div style="height:20px"></div>';
  /* Nút hành động ở thanh đáy chung của khung (frame footer, .vf): giao diện mới tô
     thanh kính và nút chính có mặt trăng; giao diện cũ giữ thanh trắng như mọi màn. */
  var k = frame('Hồ sơ nhân sự', html, nut.length ? { footer: '<div style="display:flex;flex-direction:row;gap:8px">' + nut.join('') + '</div>' } : {});
  var goi = async function (method, args, xong) {
    busy(true);
    try { var moi = await api(method, Object.assign({ ma: kq.ma, ban_luu: kq.ban_luu }, args)); hsTraVe(moi, xong); hsVe(moi); }
    catch (e) { busy(false); toast(errMsg(e), 5500); }
  };
  var bam = async function (e) {
    var t;
    if (await ppCuaToiBam(e, kq)) return;
    if (e.target.closest('[data-hscv]')) { hsCvTay = null; return go(function () { hsCongViecVe(hsKq); }); }
    if ((t = e.target.closest('[data-hsphan]'))) return go(function () { hsPhanVe(hsKq, t.getAttribute('data-hsphan')); });
    if ((t = e.target.closest('[data-hstsnhan]'))) return tsMoNhan({ ma: t.getAttribute('data-hstsnhan') }, null);
    if ((t = e.target.closest('[data-hsts]'))) return tbiMo(t.getAttribute('data-hsts'));
    if (e.target.closest('[data-hstusua]')) return go(scrHsTuSua);
    if (e.target.closest('[data-hsdoitk]')) { hsTkMoi = null; return go(scrHsDoiTk); }
    if (e.target.closest('[data-hstkmo]')) { hsTkMo = !hsTkMo; return hsVe(hsKq); }
    if (e.target.closest('[data-hsdy]')) return goi('vagabond.ho_so_nhan_su.dong_y', {}, 'Đã ghi bạn đồng ý. Giờ tải được giấy tờ.');
    if (e.target.closest('[data-hsgui]')) {
      if ((kq.thieu || []).length) { toast('Còn thiếu: ' + kq.thieu.slice(0, 3).join('; ') + '.', 5000); return; }
      if (kq.tu_kiem && (kq.tu_kiem.loi || []).length) { toast(kq.tu_kiem.loi[0], 6000); return; }
      if (!(await confirmSheet('Gửi hồ sơ cho ' + ndc + '?', 'Gửi rồi thì chờ ' + ndc + ' duyệt. Bị trả lại thì sửa đúng phần được mở.', 'Gửi duyệt'))) return;
      return goi('vagabond.ho_so_nhan_su.gui', {}, 'Đã gửi hồ sơ. ' + ndc + ' duyệt trong Việc cần làm.');
    }
    if (e.target.closest('[data-hsduyet]')) {
      var moQuyen = kq.cong_viec && kq.cong_viec.gt.ten_bo_phan ? ' Tài khoản được mở phân hệ của bộ phận ' + kq.cong_viec.gt.ten_bo_phan + ' (người mới tự chọn, xem kỹ trước khi duyệt).' : '';
      if (!(await confirmSheet('Duyệt hồ sơ ' + (kq.ho_ten || '') + '?', 'Hồ sơ khoá lại, hệ thống tạo hồ sơ Nhân viên.' + moQuyen, 'Duyệt hồ sơ'))) return;
      return goi('vagabond.ho_so_nhan_su.duyet', {}, 'Đã duyệt hồ sơ nhân sự.');
    }
    if (e.target.closest('[data-hstra]')) {
      var ra = await hsTraLaiSheet(kq);
      if (!ra) return;
      return goi('vagabond.ho_so_nhan_su.tra_lai', { phan: JSON.stringify(ra.phan), ly_do: ra.ly_do }, 'Đã trả lại ' + ra.phan.length + ' phần cho người mới.');
    }
    if (e.target.closest('[data-hsmoi]')) {
      busy(true);
      try { await api('vagabond.ho_so_nhan_su.gui_lai_thu_moi', { ma: kq.ma }); busy(false); toast('Đã gửi lại email mời.', 3500); }
      catch (e2) { busy(false); toast(errMsg(e2), 5000); }
    }
  };
  hsGanBam(k, bam);
}

/* ==================== v917 phần Công việc ở tiệm (anh Việt 19/12/2026) ====================
   Hồ sơ mời bằng số điện thoại: người mời chỉ nhập số, người mới tự điền họ tên, bộ phận, nơi làm,
   ngày bắt đầu, loại nhân viên, email. Bộ phận chọn ở đây chưa cấp quyền; người duyệt xem rồi bấm
   Duyệt hồ sơ thì máy mới xếp gói quyền theo bộ phận (máy chủ ho_so_nhan_su.luu_cong_viec, duyet). */
var HS_LOAI_NV_PHU = { 'Toàn thời gian': 'Làm theo ca cố định, lương theo tháng.', 'Bán thời gian': 'Làm theo giờ đăng ký, lương theo giờ.' };
var hsCvTay = null;

/* THUẦN: số phần đã xong và tổng, tính cả phần Công việc ở tiệm khi hồ sơ có phần này. */
function hsSoPhan(kq) {
  var xong = +kq.xong || 0, tong = +kq.tong || 0, cv = kq.cong_viec;
  if (cv) { tong += 1; if (!(cv.thieu || []).length && !(cv.thieu_han || []).length) xong += 1; }
  return { xong: xong, tong: tong };
}

/* THUẦN: dòng tóm tắt phần Công việc ở tiệm (bộ phận, nơi làm, ngày bắt đầu). */
function hsCvTomTat(gt) {
  gt = gt || {};
  return [gt.ten_bo_phan, gt.chi_nhanh, gt.ngay_bat_dau ? 'từ ' + hsDmy(gt.ngay_bat_dau) : '', gt.loai_nv].filter(Boolean).join(' · ');
}

function hsCongViecDong(kq) {
  var cv = kq.cong_viec;
  if (!cv) return '';
  var thieu = cv.thieu || [];
  var n = +cv.bi_tra ? ['Cần sửa', 'r'] : (!thieu.length ? ((cv.thieu_han || []).length ? HS_PHAN_NHAN.han : ['Xong', 'g']) : (hsCvTomTat(cv.gt) || cv.gt.ho_ten ? ['Đang điền', 'y'] : ['Chưa điền', 'r']));
  var phu = thieu.length ? 'Còn thiếu: ' + thieu.join(', ').toLowerCase() : ((cv.thieu_han || []).length ? 'Bổ sung trong 30 ngày: ' + cv.thieu_han.join(', ').toLowerCase() : hsCvTomTat(cv.gt));
  return '<div role="button" tabindex="0" data-phim="1" data-hscv="1" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;padding:12px 0;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(cv.ten) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;overflow-wrap:anywhere">' + h(phu) + '</div></div>' +
    hsChip(n[0], n[1]) + '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
}

function hsCongViecVe(kq) {
  hsKq = kq;
  var cv = kq.cong_viec;
  if (!cv) return hsVe(kq);
  /* v943: suaEmail là hồ sơ đã duyệt còn thiếu email, chỉ ô Email mở. */
  var sua = !!+cv.sua, suaEmail = !sua && !!+cv.sua_email, chon = cv.chon || {};
  if (!hsCvTay) {
    var dsDiem = chon.diem || [];
    var diem = (dsDiem.filter(function (x) { return x.ten === cv.gt.chi_nhanh; })[0] || {}).k || '';
    hsCvTay = { ho_ten: cv.gt.ho_ten || '', bo_phan: cv.gt.bo_phan || '', ten_bo_phan: cv.gt.ten_bo_phan || '', diem: diem,
      chi_nhanh: cv.gt.chi_nhanh || '', ngay_bat_dau: cv.gt.ngay_bat_dau || '', loai_nv: cv.gt.loai_nv || '', email: cv.gt.email || '' };
  }
  var s = hsCvTay;
  var nhan = function (t, phu, tuy) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:14px 0 4px">' + t +
      (tuy ? ' <span style="font-weight:600;color:var(--ui-text-3,#667085)">(' + (tuy === true ? 'không bắt buộc' : tuy) + ')</span>' : '') + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-2px 0 6px;line-height:1.45">' + phu + '</div>' : '');
  };
  var o = function (id, gt, them) { return '<input class="nt" data-hscvo="' + id + '" style="height:46px" value="' + h(gt || '') + '"' + (them || '') + (sua || suaEmail ? '' : ' disabled') + '>'; };
  var chips = function (attr, ds, dang) {
    return kmHangChip(ds.map(function (x) {
      return posChipNut(attr + '="' + h(x.k) + '"' + (sua ? '' : ' disabled'), h(x.t), dang === x.k, false, '#0d9488').replace('style="', 'style="min-height:44px;');
    }).join(''));
  };
  var dsDiem = (chon.diem || []).map(function (x) { return { k: x.k, t: x.ten }; });
  var dsLoai = (chon.loai_nv || ['Toàn thời gian', 'Bán thời gian']).map(function (x) { return { k: x, t: x }; });
  var oEmail = nhan('Email', 'Để nhận bảng lương và hợp đồng gửi ký. Đăng nhập vẫn bằng số điện thoại.', 'bổ sung trong 30 ngày') +
    o('email', s.email, ' type="email" inputmode="email" maxlength="140" autocomplete="email"');
  /* Hồ sơ đã duyệt chỉ còn ô Email là sửa được: không bày lại các ô đã khoá thành ô nhập. */
  var than = suaEmail ? '<div class="card" style="padding:12px 16px 16px"><div style="font-size:15px;font-weight:700">' + h(s.ho_ten) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' + h(hsCvTomTat(cv.gt)) + '</div>' + oEmail + '</div>' :
    '<div class="card" style="padding:4px 16px 16px">' +
    nhan('Họ và tên', 'Ghi đúng như trên căn cước.') + o('ho_ten', s.ho_ten, ' maxlength="140" autocomplete="name"') +
    nhan('Bộ phận', 'Bộ phận bạn làm. Người duyệt hồ sơ xem lại trước khi mở quyền.') +
    '<button type="button" data-hscvbp="1"' + (sua ? '' : ' disabled') + ' style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px;color:var(--ui-ink,#101828)">' +
      (s.ten_bo_phan ? h(s.ten_bo_phan) : '<span style="color:var(--ui-text-3,#98a2b3)">Chọn bộ phận</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
    (dsDiem.length ? nhan('Nơi làm', 'Chi nhánh bạn chấm công.', true) + chips('data-hscvdiem', [{ k: '', t: 'Chưa chọn' }].concat(dsDiem), s.diem) :
      (s.chi_nhanh ? nhan('Nơi làm') + '<div style="font-size:15px">' + h(s.chi_nhanh) + '</div>' : '')) +
    nhan('Ngày bắt đầu làm', 'Ngày đầu tiên đi làm ở tiệm.') + o('ngay_bat_dau', s.ngay_bat_dau, ' type="date"') +
    nhan('Loại nhân viên', HS_LOAI_NV_PHU[s.loai_nv] || 'Toàn thời gian lương tháng, bán thời gian lương giờ.') + chips('data-hscvlnv', dsLoai, s.loai_nv) +
    oEmail + '</div>';
  var ghi = sua ? '' : suaEmail ? 'Hồ sơ đã duyệt, còn thiếu email. Cần đổi bộ phận, nơi làm thì báo Kế toán.' : (kq.trang_thai === 'Đã duyệt' ? 'Hồ sơ đã duyệt. Cần đổi bộ phận, nơi làm thì báo Kế toán.' : 'Phần này đang khoá vì hồ sơ đã gửi duyệt.');
  var html = (+cv.bi_tra ? '<div class="card" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca;font-size:15px;color:#b42318">' + h(kq.nguoi_duyet_chu || 'Kế toán') + ' trả lại phần này: ' + h(kq.ly_do_tra_lai) + '</div>' : '') +
    than + (ghi ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">' + h(ghi) + '</div>' : '') + '<div style="height:20px"></div>';
  var el = frame(cv.ten, html, sua || suaEmail ? { footer: '<button type="button" class="btn" data-hscvluu="1" style="margin:0;min-height:48px">' + (sua ? 'Lưu phần này' : 'Lưu email') + '</button>' } : {});
  var docO = function () { el.querySelectorAll('[data-hscvo]').forEach(function (x) { s[x.getAttribute('data-hscvo')] = x.value; }); };
  var bam = async function (e) {
    var t;
    if (!sua && !suaEmail) return;
    if ((t = e.target.closest('[data-hscvdiem]'))) { docO(); s.diem = t.getAttribute('data-hscvdiem'); return hsCongViecVe(kq); }
    if ((t = e.target.closest('[data-hscvlnv]'))) { docO(); s.loai_nv = t.getAttribute('data-hscvlnv'); return hsCongViecVe(kq); }
    if (e.target.closest('[data-hscvbp]')) {
      docO();
      var bp = (chon.bo_phan || []).map(function (x) { return { value: x.k, label: x.ten }; });
      if (!bp.length) { toast('Chưa có bộ phận nào. Báo Kế toán thêm bộ phận ở Cài đặt nhân sự.', 4500); return; }
      sheet('Chọn bộ phận', bp, s.bo_phan, function (it) { s.bo_phan = it.value; s.ten_bo_phan = it.label; hsCongViecVe(kq); }, true);
      return;
    }
    if (e.target.closest('[data-hscvluu]')) {
      docO();
      busy(true);
      try {
        var moi = await api('vagabond.ho_so_nhan_su.luu_cong_viec', { ma: kq.ma, ban_luu: kq.ban_luu,
          du_lieu: JSON.stringify({ ho_ten: s.ho_ten, bo_phan: s.bo_phan, diem: s.diem, ngay_bat_dau: s.ngay_bat_dau, loai_nv: s.loai_nv, email: s.email }) });
        hsTraVe(moi, sua ? 'Đã lưu phần Công việc ở tiệm.' : 'Đã lưu email.'); hsCvTay = null; hsVe(moi);
      } catch (er) { busy(false); toast(errMsg(er), 5500); }
    }
  };
  hsGanBam(el, bam);
}

/* Gắn một hàm bấm cho thân màn và thanh đáy của khung (thanh đáy nằm ngoài thân màn).
   Gán bằng onclick trên phần tử vừa vẽ nên vẽ lại màn không chồng thêm bộ nghe. */
function hsGanBam(than, bam) {
  than.onclick = bam;
  var vf = than.parentNode && than.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}

/* Trả lại: chọn phần cần sửa (chip chọn nhiều) và ghi lý do (ảnh ob5). */
function hsTraLaiSheet(kq) {
  return new Promise(function (res) {
    var chon = [];
    var ov = document.createElement('div'); ov.className = 'sh';
    var dsPhan = (kq.cong_viec ? [{ k: 'cong_viec', ten: kq.cong_viec.ten }] : []).concat((kq.phan || []).filter(function (p) { return p.tt !== 'an'; }));
    var ve = function () {
      ov.innerHTML = '<div class="shb" style="padding:20px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
        '<div style="font-size:17px;font-weight:700;margin-bottom:8px">Trả lại hồ sơ</div>' +
        '<div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin:12px 0 8px">PHẦN CẦN SỬA</div>' +
        kmHangChip(dsPhan.map(function (p) {
          return posChipNut('data-hstrp="' + h(p.k) + '"', h(p.ten), chon.indexOf(p.k) >= 0, false, '#0f172a').replace('style="', 'style="min-height:44px;');
        }).join('')) +
        '<div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin:16px 0 8px">LÝ DO</div>' +
        '<textarea class="nt" data-hsld="1" rows="3" maxlength="500" placeholder="Ví dụ: ảnh mặt sau bị loá, chụp lại giúp"></textarea>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:8px 0 12px;line-height:1.5">Người mới nhận việc Sửa hồ sơ, chỉ mở lại phần bị trả. Các phần khác giữ nguyên.</div>' +
        '<button class="btn" data-y style="min-height:48px">' + (chon.length ? 'Trả lại ' + chon.length + ' phần' : 'Chọn phần cần sửa') + '</button>' +
        '<button class="btn gh" data-n style="margin-top:8px;min-height:48px">Huỷ</button></div>';
    };
    ve();
    document.body.appendChild(ov);
    var ldGiu = '';
    ov.addEventListener('input', function (e) { if (e.target.hasAttribute('data-hsld')) ldGiu = e.target.value; });
    ov.addEventListener('click', function (e) {
      var t;
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); res(null); return; }
      if ((t = e.target.closest('[data-hstrp]'))) {
        var p = t.getAttribute('data-hstrp'), i = chon.indexOf(p);
        if (i >= 0) chon.splice(i, 1); else chon.push(p);
        ve(); ov.querySelector('[data-hsld]').value = ldGiu; return;
      }
      if (e.target.hasAttribute('data-y')) {
        var ld = String(ldGiu || '').trim();
        if (!chon.length) { toast('Chọn phần cần sửa.', 3000); return; }
        if (ld.length < 3) { toast('Ghi lý do để người mới biết sửa gì.', 3000); return; }
        ov.remove(); res({ phan: chon.slice(), ly_do: ld });
      }
    });
  });
}

/* ---------- Một phần của hồ sơ: người mới sửa, người duyệt xem ---------- */
var HS_O_PHAN = {
  co_ban: ['ngay_sinh', 'gioi_tinh', 'thuong_tru', 'noi_o'],
  cccd: ['so_cccd', 'ngay_cap'],
  ngan_hang: ['ngan_hang', 'so_tai_khoan', 'chu_tai_khoan'],
  hoc_van: ['trinh_do', 'khong_co_bang_thpt', 'ly_do_khong_bang', 'bang_cap', 'chung_chi', 'kham_sk_het_han'],
  them: ['nguoi_khan_cap', 'sdt_khan_cap', 'hon_nhan', 'ma_so_thue', 'nguoi_phu_thuoc', 'dan_toc', 'ton_giao']
};
var hsTay = null;      /* ô đang sửa của phần đang mở */
var hsTayGoc = '';     /* bản máy chủ của phần đó, để biết còn sửa chưa lưu không */

/* THUẦN: dữ liệu một phần lấy từ hồ sơ máy chủ trả về. */
function hsLayPhan(hs, k) {
  var ra = {};
  (HS_O_PHAN[k] || []).forEach(function (o) {
    var v = hs ? hs[o] : null;
    ra[o] = (o === 'bang_cap' || o === 'chung_chi') ? JSON.parse(JSON.stringify(v || [])) : (v == null ? '' : v);
  });
  return ra;
}
function hsDaSua() { return !!hsTay && JSON.stringify(hsTay) !== hsTayGoc; }

function hsPhanVe(kq, k, giuTay) {
  hsKq = kq;
  var p = (kq.phan || []).filter(function (x) { return x.k === k; })[0];
  if (!p) return hsVe(kq);
  var sua = !!+p.sua;
  var cd = kq.che_do || {};
  var hien = function (muc) { return cd[muc] !== 'an'; };
  var bb = function (muc) { return cd[muc] === 'bb'; };
  /* v943: chữ sau tên mục theo mức cài đặt. */
  var mucChu = function (muc) { return bb(muc) ? '' : (cd[muc] === 'han' ? '(bổ sung trong 30 ngày)' : '(không bắt buộc)'); };
  var hs = kq.ho_so || {}, tep = hs.tep || {};
  if (!giuTay || !hsTay) { hsTay = hsLayPhan(hs, k); hsTayGoc = JSON.stringify(hsTay); }
  var s = hsTay;
  /* v793, Codex #741: bổ sung sau duyệt chỉ điền ô còn trống; ô đã có giữ nguyên. */
  var bs = !!+kq.bo_sung;
  var daCo = function (id) { var v = hs[id]; return bs && v != null && String(v).trim() !== '' && String(v) !== '0' && String(v) !== '[]'; };
  var nhan = function (t, muc, phu) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">' + t +
      (muc && !bb(muc) ? ' <span style="font-weight:600;color:var(--ui-text-3,#667085)">' + mucChu(muc) + '</span>' : '') + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 4px">' + phu + '</div>' : '');
  };
  var o = function (id, gt, them, khoa) {
    return '<input class="nt" data-hso="' + id + '" style="height:46px" value="' + h(gt == null ? '' : gt) + '"' + (them || '') + (sua && !khoa && !daCo(id) ? '' : ' disabled') + '>';
  };
  /* v943: bổ sung sau duyệt: dòng bằng, chứng chỉ đã có tệp thì khoá, dòng chưa có tệp còn sửa, bỏ được. */
  var dongKhoa = function (x) { return bs && !!(x.khe && tep[x.khe]); };
  var vung = function (id, gt) { return '<textarea class="nt" data-hso="' + id + '" rows="2" maxlength="300"' + (sua && !daCo(id) ? '' : ' disabled') + '>' + h(gt || '') + '</textarea>'; };
  var chips = function (id, ds, gt) {
    if (!sua || daCo(id)) return '<div style="font-size:15px;font-weight:700;padding:8px 0">' + h(gt || 'Chưa chọn') + '</div>';
    return kmHangChip(ds.map(function (x) {
      return posChipNut('data-hschip1="' + id + '" data-v="' + h(x) + '"', h(x), gt === x, false, '#0f172a').replace('style="', 'style="min-height:44px;');
    }).join(''));
  };
  /* Ô tải tệp: trạng thái, nút xem, tải lại, xoá. */
  var oTep = function (khe, ten, phu) {
    var t = tep[khe];
    var nut = '';
    if (t) nut += '<button type="button" class="btn gh" data-hsxem="' + khe + '" style="margin:0;min-height:44px;flex:1 1 0">Xem</button>';
    if (t && +t.thay) {
      nut += '<button type="button" class="btn' + (t.mo_lai ? '' : ' gh') + '" data-hstai="' + khe + '" style="margin:0;min-height:44px;flex:1 1 0">Tải lại</button>';
    } else if (sua && !(bs && t)) {
      nut += '<button type="button" class="btn' + (t ? ' gh' : '') + '" data-hstai="' + khe + '" style="margin:0;min-height:44px;flex:1 1 0">' + (t ? 'Tải lại' : (khe.indexOf('cccd') === 0 ? 'Chụp hoặc chọn ảnh' : 'Tải ảnh hoặc PDF')) + '</button>';
      if (t) nut += '<button type="button" class="btn gh" data-hsxoatep="' + khe + '" aria-label="Xoá tệp ' + h(ten) + '" style="margin:0;min-height:44px;width:52px;flex:none">🗑</button>';
    }
    if (t && +kq.cho_mo_lai) {
      nut += t.mo_lai ? '<button type="button" class="btn gh" data-hsgiutep="' + khe + '" style="margin:0;min-height:44px;flex:1 1 0">Giữ tệp này</button>'
        : '<button type="button" class="btn gh" data-hsmolai="' + khe + '" style="margin:0;min-height:44px;flex:1 1 0">Cho tải lại</button>';
    }
    return '<div data-hskhe="' + khe + '" style="border:1.5px ' + (t && t.mo_lai ? 'solid #fecdca;background:#fef3f2' : t ? 'solid #86efac;background:#f0fdf4' : 'dashed #d0d5dd;background:#fff') + ';border-radius:var(--ui-r-18,12px);padding:12px;margin-top:8px">' +
      '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:8px;align-items:center">' +
      '<div style="min-width:0"><div style="font-size:15px;font-weight:700">' + h(ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' + h(t ? (t.ten + ' · ' + t.kb + ' KB') : (phu || 'Chưa tải')) + '</div></div>' +
      (t && t.mo_lai ? hsChip(+kq.la_chu ? 'Cần tải lại' : 'Chờ tải lại', 'r') : t ? hsChip('Đã tải', 'g') : hsChip('Chưa tải', 'x')) + '</div>' +
      (t && t.mo_lai ? '<div style="font-size:13px;color:var(--ui-loi,#b42318);margin-top:8px;line-height:1.45;overflow-wrap:anywhere">Lý do: ' + h(t.mo_lai) + '</div>' : '') +
      (nut ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px">' + nut + '</div>' : '') + '</div>';
  };
  var than = '';
  if (k === 'co_ban') {
    than = '<div class="card" style="padding:4px 16px 16px">' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:12px">Lấy từ phiếu onboard: ' + h([kq.ho_ten, kq.sdt, kq.email].filter(Boolean).join(' · ')) + '</div>' +
      (hien('ngay_sinh') ? nhan('Ngày sinh', 'ngay_sinh') + o('ngay_sinh', s.ngay_sinh, ' type="date"') : '') +
      (hien('gioi_tinh') ? nhan('Giới tính', 'gioi_tinh') + chips('gioi_tinh', (kq.chon || {}).gioi_tinh || [], s.gioi_tinh) : '') +
      (hien('thuong_tru') ? nhan('Nơi thường trú', 'thuong_tru', 'Ghi như trên căn cước.') + vung('thuong_tru', s.thuong_tru) : '') +
      (hien('noi_o') ? nhan('Nơi ở hiện tại', 'noi_o') + vung('noi_o', s.noi_o) +
        (sua ? '<button type="button" class="btn gh" data-hsgiong="1" style="margin:8px 0 0;min-height:44px">Giống nơi thường trú</button>' : '') : '') + '</div>';
  } else if (k === 'cccd') {
    than = '<div class="card" style="padding:4px 16px 16px">' +
      (hien('so_cccd') ? nhan('Số căn cước', 'so_cccd', '12 chữ số. Chứng minh nhân dân cũ 9 chữ số.') + o('so_cccd', s.so_cccd, ' data-khong-ngan="số căn cước" inputmode="numeric" maxlength="16"') +
        nhan('Ngày cấp', 'so_cccd') + o('ngay_cap', s.ngay_cap, ' type="date"') : '') + '</div>';
    if (hien('anh_cccd')) {
      than += '<div class="card" style="padding:12px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">ẢNH CĂN CƯỚC</div>' +
        oTep('cccd_1', 'Mặt trước', 'Chụp rõ chữ, không loá') + oTep('cccd_2', 'Mặt sau', 'Chụp rõ chữ, không loá') +
        '</div>';
    }
  } else if (k === 'ngan_hang') {
    than = '<div class="card" style="padding:4px 16px 16px">' +
      nhan('Ngân hàng', 'tai_khoan') +
      '<button type="button" data-hsnh="1"' + (sua ? '' : ' disabled') + ' style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:var(--ui-r-14,10px);border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
      (s.ngan_hang ? h(s.ngan_hang) : '<span style="color:var(--ui-text-3,#98a2b3)">Chọn ngân hàng</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
      nhan('Số tài khoản', 'tai_khoan') + o('so_tai_khoan', s.so_tai_khoan, ' data-khong-ngan="số tài khoản" inputmode="numeric" maxlength="24"') +
      nhan('Tên chủ tài khoản', 'tai_khoan', 'Tài khoản đứng tên chính bạn. Hệ thống tự viết in hoa không dấu như trên thẻ.') + o('chu_tai_khoan', s.chu_tai_khoan, ' maxlength="140" autocapitalize="characters"') + '</div>';
  } else if (k === 'hoc_van') {
    var duoi = s.trinh_do === 'Dưới THPT';
    than = '<div class="card" style="padding:4px 16px 16px">';
    if (hien('bang_thpt')) {
      than += nhan('Trình độ cao nhất', 'bang_thpt') + chips('trinh_do', (kq.chon || {}).trinh_do || [], s.trinh_do);
      if (s.trinh_do && !duoi) {
        than += +s.khong_co_bang_thpt ? '' : oTep('bang_thpt', 'Bằng tốt nghiệp THPT', 'Ảnh hoặc PDF');
        than += '<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:12px;margin-top:12px;min-height:44px">' +
          '<div><div style="font-size:15px;font-weight:700">Không có bằng THPT</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Mất bằng, đang làm lại thì bật lên và ghi lý do.</div></div>' +
          (sua ? tdCongTac('data-hskhongbang="1" aria-label="Không có bằng THPT"', +s.khong_co_bang_thpt) : hsChip(+s.khong_co_bang_thpt ? 'Không có' : 'Có bằng', 'x')) + '</div>' +
          (+s.khong_co_bang_thpt ? nhan('Lý do') + vung('ly_do_khong_bang', s.ly_do_khong_bang) : '');
      } else if (duoi) {
        than += '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Chọn Dưới THPT thì không cần bằng THPT.</div>';
      }
    }
    than += '</div>';
    if (hien('bang_sau')) {
      than += '<div class="card" style="padding:12px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">BẰNG SAU THPT' + (bb('bang_sau') ? '' : cd.bang_sau === 'han' ? ' (BỔ SUNG TRONG 30 NGÀY)' : ' (NẾU CÓ)') + '</div>' +
        (s.bang_cap || []).map(function (b, i) {
          return '<div style="border-top:1px solid #f2f4f7;margin-top:12px;padding-top:4px">' +
            nhan('Trường') + o('bang_cap.' + i + '.truong', b.truong, ' maxlength="140"', dongKhoa(b)) +
            '<div style="display:grid;grid-template-columns:2fr 1fr;gap:12px"><div>' + nhan('Ngành') + o('bang_cap.' + i + '.nganh', b.nganh, ' maxlength="140"', dongKhoa(b)) + '</div>' +
            '<div>' + nhan('Năm') + o('bang_cap.' + i + '.nam', b.nam, ' data-khong-ngan="năm" inputmode="numeric" maxlength="4"', dongKhoa(b)) + '</div></div>' +
            (b.khe ? oTep(b.khe, 'Tệp bằng', 'Ảnh hoặc PDF') : (sua ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Bấm Lưu phần này rồi tải tệp bằng.</div>' : '')) +
            (sua && !dongKhoa(b) ? '<button type="button" class="btn gh" data-hsbodong="bang_cap.' + i + '" style="margin:8px 0 0;min-height:44px">Bỏ bằng này</button>' : '') + '</div>';
        }).join('') +
        (sua ? '<button type="button" class="btn gh" data-hsthemdong="bang_cap" style="margin:12px 0 0;min-height:44px;border-style:dashed">+ Thêm bằng</button>' : '') +
        ((s.bang_cap || []).length || sua ? '' : '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Không có.</div>') + '</div>';
    }
    if (hien('chung_chi')) {
      than += '<div class="card" style="padding:12px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">CHỨNG CHỈ NGHỀ, AN TOÀN THỰC PHẨM' + (cd.chung_chi === 'han' ? ' (BỔ SUNG TRONG 30 NGÀY)' : '') + '</div>' +
        (s.chung_chi || []).map(function (c, i) {
          return '<div style="border-top:1px solid #f2f4f7;margin-top:12px;padding-top:4px">' +
            nhan('Tên chứng chỉ') + o('chung_chi.' + i + '.ten', c.ten, ' maxlength="140"', dongKhoa(c)) +
            nhan('Hết hạn', null, 'Để trống nếu không có hạn. Có hạn thì hệ thống nhắc trước.') + o('chung_chi.' + i + '.het_han', c.het_han, ' type="date"', dongKhoa(c)) +
            (c.khe ? oTep(c.khe, 'Tệp chứng chỉ', 'Ảnh hoặc PDF') : (sua ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Bấm Lưu phần này rồi tải tệp.</div>' : '')) +
            (sua && !dongKhoa(c) ? '<button type="button" class="btn gh" data-hsbodong="chung_chi.' + i + '" style="margin:8px 0 0;min-height:44px">Bỏ chứng chỉ này</button>' : '') + '</div>';
        }).join('') +
        (sua ? '<button type="button" class="btn gh" data-hsthemdong="chung_chi" style="margin:12px 0 0;min-height:44px;border-style:dashed">+ Thêm chứng chỉ</button>' : '') + '</div>';
    }
    if (hien('syll') || hien('kham_sk')) {
      than += '<div class="card" style="padding:12px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">GIẤY TỜ KHÁC</div>' +
        (hien('syll') ? oTep('syll', ('Sơ yếu lý lịch ' + mucChu('syll')).trim(), 'Ảnh hoặc PDF') : '') +
        (hien('kham_sk') ? oTep('kham_sk', ('Giấy khám sức khoẻ ' + mucChu('kham_sk')).trim(), 'Ảnh hoặc PDF') +
          nhan('Giấy khám sức khoẻ hết hạn', null, 'Hệ thống nhắc bạn và ' + (kq.nguoi_duyet_chu || 'Phòng Nhân sự') + ' trước ngày này.') + o('kham_sk_het_han', s.kham_sk_het_han, ' type="date"') : '') + '</div>';
    }
  } else if (k === 'them') {
    than = '<div class="card" style="padding:4px 16px 16px">' +
      (hien('khan_cap') ? nhan('Người liên hệ khẩn cấp', 'khan_cap', 'Tên và quan hệ, ví dụ Nguyễn Văn A, anh trai.') + o('nguoi_khan_cap', s.nguoi_khan_cap, ' maxlength="140"') +
        nhan('Số điện thoại khẩn cấp', 'khan_cap') + o('sdt_khan_cap', s.sdt_khan_cap, ' inputmode="tel" maxlength="20"') : '') +
      (hien('hon_nhan') ? nhan('Tình trạng hôn nhân', 'hon_nhan') + chips('hon_nhan', (kq.chon || {}).hon_nhan || [], s.hon_nhan) : '') +
      (hien('ma_so_thue') ? nhan('Mã số thuế cá nhân', 'ma_so_thue', 'Từ 01/07/2025 mã số thuế cá nhân là số căn cước 12 số.') + o('ma_so_thue', s.ma_so_thue, ' data-khong-ngan="mã số thuế" inputmode="numeric" maxlength="18"') : '') +
      (hien('phu_thuoc') ? nhan('Người phụ thuộc', 'phu_thuoc', 'Người bạn đăng ký giảm trừ gia cảnh, mỗi người một dòng. Không có ai thì ghi Không có.') + vung('nguoi_phu_thuoc', s.nguoi_phu_thuoc) : '') +
      (hien('dan_toc') ? nhan('Dân tộc', 'dan_toc') + o('dan_toc', s.dan_toc, ' maxlength="60"') + nhan('Tôn giáo', 'dan_toc') + o('ton_giao', s.ton_giao, ' maxlength="60"') : '') + '</div>';
  }
  var ghi = '';
  if (sua && !+kq.da_dong_y && (k === 'cccd' || k === 'hoc_van')) ghi = 'Bấm Tôi đã đọc và đồng ý ở màn Hồ sơ nhân sự trước khi tải giấy tờ.';
  else if (!sua && +kq.la_chu && Object.keys(tep).some(function (x) { return +tep[x].thay && hsPhanCuaKhe(x) === k; })) ghi = 'Hồ sơ đã duyệt. Phần này chỉ thay được tệp có nút Tải lại.';
  else if (!sua && +kq.la_chu) ghi = kq.trang_thai === 'Trả lại' ? 'Phần này không bị trả lại nên giữ nguyên.' : (+kq.tu_sua ? 'Hồ sơ đã duyệt. Đổi email, nơi ở, mã số thuế, tài khoản nhận lương ở màn Hồ sơ nhân sự.' : 'Hồ sơ đang chờ duyệt hoặc đã duyệt nên không sửa được.');
  /* Codex #737: câu máy kiểm của đúng phần này hiện ngay trong phần (sau khi lưu là thấy, kèm báo
     lúc lưu). Khối chỉ đọc nên nằm dưới các ô, tối đa hai câu, còn lại đếm số (luật 17). */
  var tkp = hsTkCuaPhan(kq.tu_kiem, k), tkDs = tkp.loi.concat(tkp.cb);
  var tkHtml = tkDs.length ? '<div class="card" data-hstkphan="' + h(k) + '" style="padding:4px 16px;border:1px solid ' + (tkp.loi.length ? '#fecdca' : '#fde68a') + '">' +
    hsTkDong(tkp.loi.slice(0, 2), tkp.cb.slice(0, Math.max(0, 2 - tkp.loi.length)), true) +
    (tkDs.length > 2 ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);padding:4px 0 8px">và ' + (tkDs.length - 2) + ' chỗ nữa ở thẻ Máy kiểm hồ sơ.</div>' : '') + '</div>' : '';
  var html = (+p.bi_tra ? '<div class="card" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca;font-size:15px;color:#b42318">' + h(kq.nguoi_duyet_chu || 'Phòng Nhân sự') + ' trả lại phần này: ' + h(kq.ly_do_tra_lai) + '</div>' : '') +
    than + tkHtml + (ghi ? '<div style="font-size:13px;color:#92400e;margin:4px 16px 12px;line-height:1.5">' + h(ghi) + '</div>' : '') +
    '<div style="height:20px"></div>';
  var el = frame(p.ten, html, sua ? { footer: '<button type="button" class="btn" data-hsluu="1" style="margin:0;min-height:48px">Lưu phần này</button>' } : {});
  var docO = function () {
    el.querySelectorAll('[data-hso]').forEach(function (x) {
      var id = x.getAttribute('data-hso'), v = x.value;
      var m = id.match(/^(bang_cap|chung_chi)\.(\d+)\.(\w+)$/);
      if (m) { if (s[m[1]][+m[2]]) s[m[1]][+m[2]][m[3]] = v; }
      else s[id] = v;
    });
  };
  var luu = async function (xong) {
    docO();
    busy(true);
    try {
      var moi = await api('vagabond.ho_so_nhan_su.luu_phan', { ma: kq.ma, phan: k, du_lieu: JSON.stringify(s), ban_luu: kq.ban_luu });
      var tkm = hsTkCuaPhan(moi && moi.tu_kiem, k);
      var giu = (moi && moi.giu_nguyen) || [];
      hsTraVe(moi, giu.length ? 'Ô đã duyệt được giữ nguyên: ' + giu.join(', ') + '. Cần đổi thì báo ' + (moi.nguoi_duyet_chu || 'Phòng Nhân sự') + '.'
        : (tkm.loi.length ? 'Đã lưu. Máy kiểm thấy cần sửa: ' + tkm.loi[0] : xong)); hsTay = null; hsPhanVe(moi, k); return moi;
    } catch (e) { busy(false); toast(errMsg(e), 5500); return null; }
  };
  /* Codex #635 vòng 2: mọi nhánh gọi veLai đã docO() TRƯỚC khi đổi hsTay (bỏ dòng, Giống nơi
     thường trú). Đọc màn thêm lần nữa ở đây sẽ lấy chữ cũ ghi đè lên dòng đã dời chỗ. */
  var veLai = function () { hsPhanVe(kq, k, true); };
  var bam = async function (e) {
    var t;
    if ((t = e.target.closest('[data-hschip1]'))) { docO(); s[t.getAttribute('data-hschip1')] = t.getAttribute('data-v'); return veLai(); }
    if (e.target.closest('[data-hskhongbang]')) { docO(); s.khong_co_bang_thpt = +s.khong_co_bang_thpt ? 0 : 1; return veLai(); }
    if (e.target.closest('[data-hsgiong]')) { docO(); s.noi_o = s.thuong_tru; return veLai(); }
    if ((t = e.target.closest('[data-hsthemdong]'))) {
      docO(); var ds = t.getAttribute('data-hsthemdong');
      if ((s[ds] || []).length >= 10) { toast('Tối đa 10 dòng.', 3000); return; }
      s[ds] = (s[ds] || []).concat([ds === 'bang_cap' ? { truong: '', nganh: '', nam: '' } : { ten: '', het_han: '' }]);
      return veLai();
    }
    if ((t = e.target.closest('[data-hsbodong]'))) {
      var pp = t.getAttribute('data-hsbodong').split('.'); docO();
      var dong = s[pp[0]][+pp[1]];
      if (dong && dong.khe && tep[dong.khe] && !(await confirmSheet('Bỏ dòng này?', 'Tệp đã tải của dòng này bị xoá khi bấm Lưu phần này.', 'Bỏ dòng'))) return;
      s[pp[0]].splice(+pp[1], 1); return veLai();
    }
    if (e.target.closest('[data-hsnh]')) {
      docO();
      var ds2;
      try { busy(true); ds2 = await api('vagabond.ho_so_nhan_su.ngan_hang_chon', {}); busy(false); }
      catch (e2) { busy(false); toast(errMsg(e2), 4500); return; }
      sheet('Chọn ngân hàng', (ds2 || []).map(function (x) { return { value: x, label: x }; }), s.ngan_hang, function (it) { s.ngan_hang = it.value; veLai(); }, true);
      return;
    }
    if (e.target.closest('[data-hsluu]')) return luu('Đã lưu ' + p.ten.toLowerCase() + '.');
    if ((t = e.target.closest('[data-hsxem]'))) return hsXemTep(kq.ma, t.getAttribute('data-hsxem'));
    if ((t = e.target.closest('[data-hsmolai],[data-hsgiutep]'))) {
      var moLai = t.hasAttribute('data-hsmolai'), kheM = t.getAttribute(moLai ? 'data-hsmolai' : 'data-hsgiutep'), lyDo = '';
      if (moLai) {
        lyDo = await promptSheet('Vì sao cần tải lại tệp này?', 'Ví dụ: ảnh mờ, tải nhầm giấy tờ khác');
        if (lyDo == null) return;
        if (String(lyDo).trim().length < 3) { toast('Ghi lý do để nhân viên biết cần tải lại gì.', 4000); return; }
      }
      busy(true);
      try {
        var moiM = await api('vagabond.ho_so_nhan_su.mo_lai_tep', { ma: kq.ma, khe: kheM, ly_do: lyDo, mo: moLai ? 1 : 0, ban_luu: kq.ban_luu });
        hsTraVe(moiM, moLai ? 'Đã cho tải lại. Nhân viên thấy ở Chấm công và Việc cần làm.' : 'Đã giữ tệp đang có.'); hsTay = null; hsPhanVe(moiM, k);
      } catch (e4) { busy(false); toast(errMsg(e4), 5000); }
      return;
    }
    if ((t = e.target.closest('[data-hsxoatep]'))) {
      var khe0 = t.getAttribute('data-hsxoatep');
      if (!(await confirmSheet('Xoá tệp này?', (tep[khe0] || {}).ten || '', 'Xoá tệp', true))) return;
      var kq0 = kq;
      docO();
      /* Tự lưu báo xung đột thì luu() đã mở bản mới: dừng, để người dùng xem rồi bấm lại. */
      if (hsDaSua()) { kq0 = await luu(''); if (!kq0 || +kq0.xung_dot) return; }
      busy(true);
      try { var moi0 = await api('vagabond.ho_so_nhan_su.xoa_tep', { ma: kq0.ma, khe: khe0, ban_luu: kq0.ban_luu }); hsTraVe(moi0, 'Đã xoá tệp.'); hsTay = null; hsPhanVe(moi0, k); }
      catch (e3) { busy(false); toast(errMsg(e3), 5000); }
      return;
    }
    if ((t = e.target.closest('[data-hstai]'))) {
      var khe = t.getAttribute('data-hstai');
      if (!+kq.da_dong_y) { toast('Bấm Tôi đã đọc và đồng ý ở màn Hồ sơ nhân sự trước khi tải giấy tờ.', 5000); return; }
      var f = await hsChonTep(khe.indexOf('cccd') === 0);
      if (!f) return;
      /* Tải tệp làm mới màn từ máy chủ: còn ô vừa gõ chưa lưu thì lưu phần trước. */
      var kq1 = kq;
      /* Codex #635: ô vừa gõ chỉ nằm trên màn tới khi đọc vào hsTay; đọc trước rồi mới so. */
      docO();
      if (hsDaSua()) { kq1 = await luu(''); if (!kq1 || +kq1.xung_dot) return; }
      return hsTaiTep(kq1, k, khe, f);
    }
  };
  hsGanBam(el, bam);
}

function hsChonTep(chiAnh) {
  return new Promise(function (ok) {
    var inp = document.createElement('input');
    inp.type = 'file'; inp.accept = chiAnh ? 'image/*' : 'image/*,application/pdf';
    inp.onchange = function () { var f = inp.files && inp.files[0]; inp.remove(); ok(f || null); };
    inp.style.display = 'none'; document.body.appendChild(inp); inp.click();
  });
}
/* Nén ảnh trên máy: cạnh dài theo Cài đặt nhân sự, thử các nấc chất lượng, chưa đủ
   nhẹ thì hạ cạnh 20% (máy chủ nén lại một lần nữa nếu còn to). */
async function hsNenAnh(f, canhDai, kb) {
  var a = await btmDocAnh(f);
  var co = hsCoNen(a.w, a.cao, canhDai);
  for (var lan = 0; lan < 5; lan++) {
    var cv = document.createElement('canvas');
    cv.width = co[0]; cv.height = co[1];
    var cx = cv.getContext('2d');
    cx.fillStyle = '#ffffff'; cx.fillRect(0, 0, co[0], co[1]);
    cx.drawImage(a.img, 0, 0, co[0], co[1]);
    var chat = [0.85, 0.75, 0.65, 0.55];
    for (var i = 0; i < chat.length; i++) {
      var b = await new Promise(function (r) { cv.toBlob(r, 'image/jpeg', chat[i]); });
      if (b && b.size <= kb * 1024) return b;
    }
    co = [Math.max(1, Math.round(co[0] * 0.8)), Math.max(1, Math.round(co[1] * 0.8))];
  }
  throw new Error('Ảnh này nén chưa xuống dưới ' + kb + ' KB. Chụp lại gần hơn hoặc chọn ảnh khác.');
}
async function hsTaiTep(kq, k, khe, f) {
  var laPdf = f.type === 'application/pdf' || /\.pdf$/i.test(f.name || '');
  if (laPdf && khe.indexOf('cccd') === 0) { toast('Ảnh căn cước chỉ nhận ảnh chụp.', 4000); return; }
  if (laPdf && f.size > 10 * 1024 * 1024) { toast('Tệp PDF tối đa 10 MB. Chụp ảnh giấy tờ thay cho PDF.', 5000); return; }
  busy(true);
  try {
    var nen = kq.nen || { canh_dai: 1600, kb: 500 };
    var blob = laPdf ? f : await hsNenAnh(f, nen.canh_dai, nen.kb);
    var fd = new FormData();
    fd.append('file', new File([blob], laPdf ? 'tep.pdf' : 'anh.jpg', { type: laPdf ? 'application/pdf' : 'image/jpeg' }));
    fd.append('ma', kq.ma); fd.append('khe', khe); fd.append('ban_luu', String(kq.ban_luu));
    var hd = { Accept: 'application/json' };
    hd['X-Frappe-' + 'CSRF-' + 'Token'] = frappe.csrf_token;
    var r = await fetch('/api/method/vagabond.ho_so_nhan_su.tai_tep', { method: 'POST', headers: hd, body: fd, credentials: 'same-origin' });
    var j = {};
    try { j = await r.json(); } catch (e0) { j = {}; }
    if (!r.ok || !j.message) {
      var loi = '';
      try { loi = JSON.parse(JSON.parse(j._server_messages || '[]')[0] || '{}').message || ''; } catch (e1) { loi = ''; }
      if (r.status === 413) loi = 'Tệp quá lớn để tải lên. Chụp ảnh giấy tờ thay cho tệp.';
      throw new Error(loi || 'Chưa tải được tệp. Thử lại, mạng yếu thì chờ một chút.');
    }
    var cbTep = j.message.canh_bao_tep || [];
    if (cbTep.length) { busy(false); toast(cbTep.join(' '), 7000); }
    else hsTraVe(j.message, 'Đã tải tệp, hệ thống đã nén và đặt tên.');
    hsTay = null;
    hsPhanVe(j.message, k);
  } catch (e) { busy(false); toast(errMsg(e), 5500); }
}
async function hsXemTep(ma, khe) {
  busy(true);
  var r;
  try { r = await api('vagabond.ho_so_nhan_su.xem_tep', { ma: ma, khe: khe }); busy(false); }
  catch (e) { busy(false); toast(errMsg(e), 5000); return; }
  var nhi = atob(r.du_lieu), mang = new Uint8Array(nhi.length);
  for (var i = 0; i < nhi.length; i++) mang[i] = nhi.charCodeAt(i);
  var url = URL.createObjectURL(new Blob([mang], { type: r.mime }));
  if (r.mime === 'application/pdf') { window.open(url, '_blank'); setTimeout(function () { URL.revokeObjectURL(url); }, 60000); return; }
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:12px 12px calc(env(safe-area-inset-bottom,0px) + 12px)">' +
    '<div style="display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">' +
    '<b style="font-size:15px;overflow-wrap:anywhere">' + h(r.ten) + '</b>' +
    '<button type="button" class="btn gh" data-n style="margin:0;width:auto;min-height:44px;padding:0 16px">Đóng</button></div>' +
    '<img src="' + url + '" alt="' + h(r.ten) + '" style="width:100%;max-height:75vh;object-fit:contain;border-radius:var(--ui-r-14,10px);background:#f2f4f7"></div>';
  document.body.appendChild(ov);
  ov.onclick = function (e) { if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); URL.revokeObjectURL(url); } };
}

/* ==================== v944 Tự sửa hồ sơ đã duyệt (anh Việt 22/12/2026) ====================
   Nhân viên tự đổi email, nơi ở, mã số thuế, người phụ thuộc: áp ngay, trang của Phòng Nhân sự tự có.
   Đổi tài khoản nhận lương: gửi số mới, Kế toán xác nhận rồi mới áp. Máy chủ: lich_su_ns. */
var HS_TU_SUA = [
  { k: 'email', t: 'Email', p: 'Nhận phiếu lương và hợp đồng để ký.', a: ' type="email" inputmode="email" maxlength="140" autocomplete="email"' },
  { k: 'noi_o', t: 'Nơi ở hiện tại', dai: 1 },
  { k: 'thuong_tru', t: 'Nơi thường trú', p: 'Ghi như trên căn cước.', dai: 1 },
  { k: 'ma_so_thue', t: 'Mã số thuế cá nhân', p: 'Từ 01/07/2025 là số căn cước 12 số.', a: ' data-khong-ngan="mã số thuế" inputmode="numeric" maxlength="18"' },
  { k: 'nguoi_phu_thuoc', t: 'Người phụ thuộc', p: 'Người đăng ký giảm trừ gia cảnh, mỗi người một dòng.', dai: 1 }
];
/* THUẦN: thẻ hai việc tự sửa trên màn hồ sơ đã duyệt, kèm trạng thái số tài khoản vừa gửi. */
function hsTuSuaHtml(kq) {
  if (!+kq.tu_sua) return '';
  var c = kq.tk_cho;
  var dong = function (attr, t, p, chip) {
    return '<div role="button" tabindex="0" data-phim="1" ' + attr + ' style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;padding:12px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + t + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;overflow-wrap:anywhere">' + p + '</div></div>' +
      (chip || '') + '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
  };
  return '<div class="card" data-hstusuathe="1" style="padding:12px 16px 4px"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Thông tin có đổi thì sửa ở đây</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0 8px;line-height:1.5">Sửa xong là Kế toán và Phòng Nhân sự thấy ngay, không cần báo ai.</div>' +
    dong('data-hstusua="1"', 'Email, nơi ở, mã số thuế', h(kq.email || 'Chưa có email')) +
    dong('data-hsdoitk="1"', 'Tài khoản nhận lương', h(c ? (c.tt === 'Chờ Kế toán' ? 'Số mới: ' + c.moi : c.moi + (c.ly_do ? '. Lý do: ' + c.ly_do : '')) : 'Đổi số thì Kế toán xác nhận rồi mới áp dụng'),
      c ? hsChip(c.tt === 'Chờ Kế toán' ? 'Chờ xác nhận' : 'Không xác nhận', c.mau) : '') + '</div>';
}
var HS_NHAN_O = function (t, p) {
  return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:14px 0 4px">' + t + '</div>' + (p ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-2px 0 6px;line-height:1.45">' + p + '</div>' : '');
};
/* Gửi một lần sửa rồi về màn hồ sơ (tải lại); hồ sơ vừa đổi ở máy khác thì màn hồ sơ hiện bản mới nhất. */
async function hsGuiSua(el, ham, du, xong) {
  var nut = el.parentNode && el.parentNode.querySelector('[data-hstsluu]');
  if (nut && nut.disabled) return;
  if (nut) nut.disabled = true;
  busy(true);
  try {
    var moi = await api('vagabond.lich_su_ns.' + ham, { ma: hsKq.ma, du_lieu: JSON.stringify(du), ban_luu: hsKq.ban_luu });
    hsKq = moi; hsTraVe(moi, xong); back();
  } catch (e) { busy(false); if (nut) nut.disabled = false; toast(errMsg(e), 5500); }
}
function scrHsTuSua() {
  var kq = hsKq || {}, hs = Object.assign({}, kq.ho_so || {}, { email: kq.email });
  var html = '<div class="card" style="padding:4px 16px 16px">' + HS_TU_SUA.map(function (x) {
    var v = hs[x.k] == null ? '' : hs[x.k];
    return HS_NHAN_O(x.t, x.p) + (x.dai ? '<textarea class="nt" data-hsts1="' + x.k + '" rows="2" maxlength="' + (x.k === 'nguoi_phu_thuoc' ? 500 : 300) + '" aria-label="' + x.t + '">' + h(v) + '</textarea>' :
      '<input class="nt" data-hsts1="' + x.k + '" style="height:46px" value="' + h(v) + '" aria-label="' + x.t + '"' + x.a + '>');
  }).join('') + '</div><div style="height:20px"></div>';
  var el = frame('Sửa thông tin liên hệ', html, { footer: '<button type="button" class="btn" data-hstsluu="1" style="margin:0;min-height:48px">Lưu thông tin</button>' });
  hsGanBam(el, function (e) {
    if (!e.target.closest('[data-hstsluu]')) return;
    var du = {};
    el.querySelectorAll('[data-hsts1]').forEach(function (o) { du[o.getAttribute('data-hsts1')] = o.value; });
    return hsGuiSua(el, 'tu_sua', du, 'Đã lưu. Kế toán và Phòng Nhân sự thấy ngay.');
  });
}
var hsTkMoi = null;
function scrHsDoiTk() {
  var kq = hsKq || {}, hs = kq.ho_so || {};
  if (!hsTkMoi || hsTkMoi.ma !== kq.ma) hsTkMoi = { ma: kq.ma, ngan_hang: '', so_tai_khoan: '', chu_tai_khoan: hs.chu_tai_khoan || '' };
  var s = hsTkMoi;
  var html = '<div class="card" style="padding:12px 16px"><div style="font-size:13px;color:var(--ui-text-2,#475467)">Đang nhận lương ở</div><div style="font-size:15px;font-weight:700;margin-top:2px;overflow-wrap:anywhere">' +
    h([hs.ngan_hang, hs.so_tai_khoan].filter(Boolean).join(' · ') || 'Chưa có tài khoản') + '</div></div>' +
    '<div class="card" style="padding:4px 16px 16px">' + HS_NHAN_O('Ngân hàng mới') +
    '<button type="button" data-hstknh="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:var(--ui-r-14,10px);border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
    (s.ngan_hang ? h(s.ngan_hang) : '<span style="color:var(--ui-text-2,#475467)">Chọn ngân hàng</span>') + ' <span style="float:right">›</span></button>' +
    HS_NHAN_O('Số tài khoản') + '<input class="nt" data-hstk1="so_tai_khoan" style="height:46px" data-khong-ngan="số tài khoản" inputmode="numeric" maxlength="24" aria-label="Số tài khoản" value="' + h(s.so_tai_khoan) + '">' +
    HS_NHAN_O('Tên chủ tài khoản', 'Tài khoản đứng tên chính bạn.') + '<input class="nt" data-hstk1="chu_tai_khoan" style="height:46px" maxlength="140" autocapitalize="characters" aria-label="Tên chủ tài khoản" value="' + h(s.chu_tai_khoan) + '"></div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">Kế toán xác nhận xong thì lương mới chuyển vào số này. Trong lúc chờ vẫn nhận ở tài khoản cũ.</div>';
  var el = frame('Đổi tài khoản nhận lương', html, { footer: '<button type="button" class="btn" data-hstsluu="1" style="margin:0;min-height:48px">Gửi Kế toán xác nhận</button>' });
  var doc = function () { el.querySelectorAll('[data-hstk1]').forEach(function (o) { s[o.getAttribute('data-hstk1')] = o.value; }); };
  hsGanBam(el, async function (e) {
    if (e.target.closest('[data-hstknh]')) {
      doc();
      var ds;
      try { busy(true); ds = await api('vagabond.ho_so_nhan_su.ngan_hang_chon', {}); busy(false); } catch (er) { busy(false); toast(errMsg(er), 4500); return; }
      sheet('Chọn ngân hàng', (ds || []).map(function (x) { return { value: x, label: x }; }), s.ngan_hang, function (it) { s.ngan_hang = it.value; scrHsDoiTk(); }, true);
      return;
    }
    if (!e.target.closest('[data-hstsluu]')) return;
    doc();
    if (!s.ngan_hang || !String(s.so_tai_khoan).trim() || !String(s.chu_tai_khoan).trim()) { toast('Chọn ngân hàng, ghi số tài khoản và tên chủ tài khoản.', 4000); return; }
    return hsGuiSua(el, 'doi_tai_khoan', { ngan_hang: s.ngan_hang, so_tai_khoan: s.so_tai_khoan, chu_tai_khoan: s.chu_tai_khoan }, 'Đã gửi Kế toán xác nhận.');
  });
}
