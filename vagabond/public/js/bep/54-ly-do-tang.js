/* ---------------- Khối Hàng tặng dùng chung: lý do chọn sẵn (v607)

   Anh Việt 20/10/2026, sau đơn #95631 cửa hàng bảo đã ghi lý do mà vẫn
   mất: *"Cho liệt kê những lý do ra cho anh duyệt rồi map lên để chỉ việc
   chọn chứ không cần phải viết tay mất thời gian"*.

   MỘT khối cho cả hai màn Bill quầy và Doanh thu Sales. Hai màn hai bản là
   hai bản sẽ lệch nhau, mà lỗi gốc chính là một màn có ô lý do còn màn kia
   không có.

   Danh sách loại và lý do ĐỌC TỪ MÁY CHỦ (hang_tang.cai_dat), màn hình không
   tự chép. Lưu bằng MỘT cửa (hang_tang.luu_tang): phương thức, loại, lý do,
   ảnh cùng một lần, thiếu là không lưu gì.

   Ghi chú Pancake CHỈ hiện để bấm chép (anh Việt chọn), không tự đổ vào. */
var TANG_CD = null;

async function tangCaiDat() {
  if (TANG_CD) return TANG_CD;
  TANG_CD = await api('vagabond.hang_tang.cai_dat', {});
  return TANG_CD;
}

/* Trạng thái chọn của từng khối, theo tiền tố id ('pb' bill quầy, 'dsv'
   doanh thu Sales). Giữ ngoài DOM để vẽ lại phần lý do khi đổi loại mà
   không mất người nhận đã gõ. */
var tangChon = {};

function tangLyDoCua(cd, loai) {
  return ((cd && cd.ly_do_san) || []).filter(function (r) { return r.loai === loai; });
}

/* Tách lý do đã lưu "<nhãn>: <phần thêm>" ra lại mã và phần thêm, để mở
   lại một đơn đã khai thì khối hiện đúng cái đã chọn. Đơn cũ gõ tay tự do
   thì không tách được, để trống cho người lập chọn lại. */
function tangTachCu(cd, d) {
  var ma = String(d.vgb_tang_ma_ly_do || '');
  var ly = String(d.vgb_tang_ly_do || '');
  var r = ((cd && cd.ly_do_san) || []).filter(function (x) { return x.ma === ma; })[0];
  if (!r) return { loai: String(d.vgb_tang_loai || ''), ma: '', them: '' };
  var them = ly.indexOf(r.nhan + ': ') === 0 ? ly.slice(r.nhan.length + 2) : '';
  return { loai: r.loai, ma: r.ma, them: them };
}

/* Kiểm như máy chủ để nút sáng hay mờ và nói thiếu gì. Máy chủ vẫn kiểm
   lại, đây chỉ để người lập thấy trước. */
/* v838 (anh Việt chốt 16/12/2026): quầy xin MỘT quản lý duyệt trước khi giao hàng tặng.
   Giám đốc tự lập, quà VIP theo đợt, đơn quản lý đã duyệt thì không hiện phần chọn. */
var TANG_QL = { cho: 'Chờ quản lý', duyet: 'Quản lý đã duyệt', tu_choi: 'Quản lý từ chối', khong: 'Không cần quản lý' };
var tangHoiQl = {};

function tangCanQl(gy, st) {
  if (!gy || gy.tu_lap_khong_can) return false;
  if (gy.ql_tt === TANG_QL.khong) return false;
  /* Codex #802: quản lý đã duyệt mà người lập đổi lý do thì máy chủ coi là một lần xin mới,
     nên phải hiện lại phần chọn quản lý (máy chủ giữ duyệt khi chỉ thêm ảnh, cùng lý do). */
  if (gy.ql_tt === TANG_QL.duyet) return !!(st && st.ma && String(st.ma).toUpperCase() !== String(gy.ma_goc || '').toUpperCase());
  return true;
}

/* Hộp trạng thái bậc quản lý, đầu khối Hàng tặng. Màu kèm chữ. */
function tangHopQl(gy) {
  if (!gy || gy.ql_tt === TANG_QL.khong || (!gy.ql_tt && gy.tu_lap_khong_can)) return '';
  var m = { cho: ['#fff7ed', '#fdba74', '#9a3412'], xanh: ['#ecfdf3', '#a6f4c5', '#05603a'], do: ['#fef2f2', '#fecaca', '#b3261e'] };
  var k, chu;
  if (gy.ql_tt === TANG_QL.cho) {
    k = 'cho';
    chu = '<b>⏳ Đang chờ ' + h(gy.ql_ten || 'quản lý') + ' duyệt</b>' + (gy.ql_luc_xin ? ' (gửi lúc ' + h(gy.ql_luc_xin) + ')' : '') +
      '. Chưa giao hàng cho khách. Duyệt xong khối này tự chuyển xanh. Muốn xin người khác thì chọn lại bên dưới rồi gửi.';
  } else if (gy.ql_tt === TANG_QL.duyet) {
    k = 'xanh';
    chu = '<b>✅ ' + h(gy.ql_ten || 'Quản lý') + ' đã duyệt' + (gy.ql_luc ? ' lúc ' + h(gy.ql_luc) : '') +
      '.</b> Giao hàng cho khách được. Giám đốc vẫn duyệt lần cuối khi ghi sổ.';
  } else if (gy.ql_tt === TANG_QL.tu_choi) {
    k = 'do';
    chu = '<b>✖️ ' + h(gy.ql_ten || 'Quản lý') + ' từ chối</b>' + (gy.ql_y_kien ? ': ' + h(gy.ql_y_kien) : '') +
      '. Không giao hàng tặng. Sửa rồi gửi lại, hoặc đổi phương thức để thu tiền khách.';
  } else {
    k = 'cho';
    chu = '<b>Cần quản lý duyệt trước khi giao hàng.</b> Chọn lý do, chọn quản lý rồi bấm gửi.';
  }
  return '<div id="tgHopQl" style="margin-bottom:10px;padding:9px 11px;background:' + m[k][0] + ';border:1px solid ' +
    m[k][1] + ';border-radius:9px;font-size:13px;color:' + m[k][2] + ';line-height:1.55">' + chu + '</div>';
}

function tangThieu(cd, st, soAnh, gy) {
  if (!st.loai) return 'Chọn loại tặng.';
  var r = ((cd && cd.ly_do_san) || []).filter(function (x) { return x.ma === st.ma; })[0];
  if (!r) return 'Chọn lý do tặng.';
  var t = String(st.them || '').replace(/\s+/g, ' ').trim();
  if (r.can && t.length < (r.toi_thieu || 0)) {
    return r.can === 'tay'
      ? 'Ghi rõ lý do, ít nhất ' + r.toi_thieu + ' ký tự: tặng cho ai, vì việc gì.'
      : 'Điền ' + String(r.nhan_can || '').toLowerCase() + '.';
  }
  if ((cd.loai_can_anh || []).indexOf(st.loai) >= 0 && !soAnh) {
    return 'Đơn Đền bù sự cố phải đính ít nhất một ảnh chứng minh.';
  }
  if (tangCanQl(gy, st) && !st.ql) return 'Chọn quản lý duyệt.';
  return '';
}

function tangSoanXem(cd, st) {
  var r = ((cd && cd.ly_do_san) || []).filter(function (x) { return x.ma === st.ma; })[0];
  if (!r) return '';
  var t = String(st.them || '').replace(/\s+/g, ' ').trim();
  return t ? r.nhan + ': ' + t : r.nhan;
}

/* Vẽ phần chọn (chip loại, danh sách lý do, ô thêm, ghi chú Pancake, ảnh,
   nút lưu) vào `o`. Gọi lại mỗi lần đổi loại hay lý do. */
function tangVeForm(px, o, cd, st, gy) {
  var s = tangHopQl(gy) + '<div style="font-size:13px;font-weight:700;margin:2px 0 6px">Loại tặng <b style="color:#b3261e">*</b></div>' +
    '<div id="' + px + 'TgLoai" style="display:flex;flex-wrap:wrap;gap:6px">' +
    (cd.chip_loai || []).map(function (c) {
      var on = c.k === st.loai;
      return '<button type="button" data-tgl="' + h(c.k) + '" style="min-height:40px;padding:7px 11px;' +
        'border-radius:10px;font-size:13px;cursor:pointer;border:1.5px solid ' +
        (on ? '#0d9488;background:#f0fdfa;color:#0f766e;font-weight:700' : '#e4e7eb;background:#fff;color:#344054') +
        '">' + h(c.ten) + '</button>';
    }).join('') + '</div>';
  if (st.loai) {
    s += '<div style="font-size:13px;font-weight:700;margin:12px 0 6px">Lý do <b style="color:#b3261e">*</b></div>' +
      '<div id="' + px + 'TgLyDo" style="display:grid;gap:6px">' +
      tangLyDoCua(cd, st.loai).map(function (r) {
        var on = r.ma === st.ma;
        return '<button type="button" data-tgm="' + h(r.ma) + '" style="display:flex;gap:9px;align-items:center;' +
          'text-align:left;min-height:44px;padding:9px 10px;border-radius:10px;font-size:13.5px;cursor:pointer;' +
          'border:1.5px solid ' + (on ? '#0d9488;background:#f0fdfa' : '#e4e7eb;background:#fff') + '">' +
          '<span style="width:18px;height:18px;border-radius:50%;flex:none;border:' +
          (on ? '6px solid #0d9488' : '2px solid #9aa5b1') + '"></span>' +
          '<span style="flex:1;min-width:0">' + h(r.nhan) +
          (r.can ? '<small style="display:block;color:#7b8794;font-size:11.5px">Cần ghi: ' + h(r.nhan_can) + '</small>' : '') +
          '</span></button>';
      }).join('') + '</div>';
  }
  var r = (cd.ly_do_san || []).filter(function (x) { return x.ma === st.ma; })[0];
  if (r && r.can) {
    s += '<div style="font-size:13px;font-weight:700;margin:12px 0 6px">' + h(r.nhan_can) +
      ' <b style="color:#b3261e">*</b></div>' +
      (r.can === 'tay'
        ? '<textarea class="tin" id="' + px + 'TgThem" rows="2" style="margin:0" placeholder="Tặng cho ai, vì việc gì">' +
          h(st.them || '') + '</textarea>'
        : '<input class="tin" id="' + px + 'TgThem" style="margin:0" value="' + h(st.them || '') + '" placeholder="' +
          h(r.nhan_can) + '">') +
      (r.can === 'nguoi' && gy && gy.khach
        ? '<div style="font-size:12px;color:#7b8794;margin-top:4px">Máy lấy sẵn tên khách trên đơn, sửa được.</div>' : '');
  }
  if (gy && gy.ghi_chu_pancake) {
    s += '<div style="margin-top:10px;padding:8px 10px;background:#f1f5f9;border-radius:9px;font-size:12.5px;' +
      'color:#3e4c59;display:flex;gap:8px;align-items:center">' +
      '<span style="flex:1;min-width:0">Ghi chú Pancake: "' + h(gy.ghi_chu_pancake) + '"</span>' +
      (r && r.can ? '<button type="button" class="btn gh" data-tgchep style="margin:0;padding:6px 10px;min-height:36px;' +
        'font-size:12.5px;width:auto">Chép vào</button>' : '') + '</div>';
  }
  s += '<label class="tin" style="margin:10px 0 0;display:flex;align-items:center;gap:9px;cursor:pointer">' +
    '<input type="file" accept="image/*" id="' + px + 'TgAnh" multiple style="display:none">' +
    '<span style="font-size:19px">📷</span>' +
    '<span style="font-size:13px;color:#475467" id="' + px + 'TgAnhT">' +
    (st.anh.length ? 'Đã chọn ' + st.anh.length + ' ảnh' : (st.soAnhCu ? 'Đã có ' + st.soAnhCu + ' ảnh, đính thêm' : 'Đính ảnh chứng minh')) +
    '</span></label>';
  var xem = tangSoanXem(cd, st);
  var thieu = tangThieu(cd, st, st.anh.length + (st.soAnhCu || 0), gy);
  if (xem) {
    s += '<div style="margin-top:10px;padding:8px 10px;background:#f8fafc;border-radius:9px;font-size:12.5px;color:#3e4c59">' +
      'Lưu thành: <b id="' + px + 'TgXem">' + h(xem) + '</b></div>';
  }
  /* v838: chọn quản lý duyệt tại quầy. Tới 8 người thì danh sách nút, mỗi nút một dòng giải thích.
     Hơn 8 người (Codex #802, AGENTS bep điều 2) thì một thẻ giá trị đang chọn, chạm mở sheet có ô tìm. */
  if (tangCanQl(gy, st)) {
    var ds = gy.ds_ql || [];
    s += '<div style="font-size:13px;font-weight:700;margin:12px 0 6px">Quản lý duyệt <b style="color:#b3261e">*</b></div>';
    if (!ds.length) {
      s += '<div style="font-size:13px;color:#b3261e;line-height:1.5">Chưa có tài khoản nào có vai Quản lý cửa hàng ' +
        'hay Giám đốc. Nhờ quản trị gán vai rồi mở lại đơn.</div>';
    } else if (ds.length > 8) {
      var chon = ds.filter(function (q) { return q.u === st.ql; })[0];
      s += '<button type="button" data-tgqlmo="1" style="display:flex;gap:9px;align-items:center;width:100%;' +
        'text-align:left;min-height:52px;padding:9px 12px;border-radius:10px;font-size:13.5px;cursor:pointer;' +
        'border:1.5px solid ' + (chon ? '#0d9488;background:#f0fdfa' : '#e4e7eb;background:#fff') + '">' +
        '<span style="flex:1;min-width:0">' + (chon
          ? '<b>' + h(chon.u_ten || chon.u) + '</b><small style="display:block;color:#7b8794;font-size:12px">' + h(chon.giai || '') + '</small>'
          : '<span style="color:#7b8794">Chạm để tìm và chọn quản lý (' + ds.length + ' người)</span>') +
        '</span><span style="color:#7b8794;font-size:18px">›</span></button>';
    } else {
      s += '<div id="' + px + 'TgQl" style="display:grid;gap:6px">' + ds.map(function (q) {
        var on = q.u === st.ql;
        return '<button type="button" data-tgql="' + h(q.u) + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="display:flex;gap:9px;align-items:center;' +
          'text-align:left;min-height:44px;padding:9px 10px;border-radius:10px;font-size:13.5px;cursor:pointer;' +
          'border:1.5px solid ' + (on ? '#0d9488;background:#f0fdfa' : '#e4e7eb;background:#fff') + '">' +
          '<span style="width:18px;height:18px;border-radius:50%;flex:none;border:' +
          (on ? '6px solid #0d9488' : '2px solid #9aa5b1') + '"></span>' +
          '<span style="flex:1;min-width:0">' + h(q.u_ten || q.u) +
          '<small style="display:block;color:#7b8794;font-size:12px">' + h(q.giai || '') + '</small></span></button>';
      }).join('') + '</div>';
    }
  }
  s += '<div id="' + px + 'TgThieu" style="margin-top:8px;font-size:12.5px;color:#b3261e;line-height:1.5;display:' +
    (thieu ? 'block' : 'none') + '">' + h(thieu) + '</div>' +
    '<button class="btn" id="' + px + 'TgLuu" style="margin:8px 0 0;' + (thieu ? 'opacity:.55' : '') + '">' +
    (tangCanQl(gy, st) ? '📨 Gửi quản lý duyệt' : '🎁 Lưu và gửi giám đốc duyệt') + '</button>';
  o.innerHTML = s;
}

/* Gắn khối vào màn. `layGhiChu` trả ghi chú hoá đơn đang gõ (hoặc null để
   giữ nguyên), `sauLuu` chạy khi lưu xong. */
async function tangGan(px, d, layGhiChu, sauLuu) {
  var o = document.getElementById(px + 'TgForm');
  if (!o) return;
  var cd, gy = {};
  try {
    cd = await tangCaiDat();
  } catch (e) {
    if (document.getElementById(px + 'TgForm') !== o) return;
    o.innerHTML = '<div style="font-size:12.5px;color:#b3261e">Không tải được danh sách lý do tặng: ' +
      h(errMsg(e)) + '. Tải lại màn.</div>';
    return;
  }
  try { gy = await api('vagabond.hang_tang.goi_y', { name: d.name }); } catch (e) { gy = {}; }
  /* Codex #813: đóng đơn này mở đơn khác (cùng ID thẻ) trong lúc chờ thì không vẽ đơn cũ lên thẻ mới. */
  if (document.getElementById(px + 'TgForm') !== o) return;
  gy.ma_goc = String(d.vgb_tang_ma_ly_do || '');
  var st = tangChon[px + d.name];
  if (!st) {
    st = tangTachCu(cd, d);
    st.anh = [];
    st.soAnhCu = gy.so_anh || 0;
    /* v838: xin lại thì chọn sẵn người đã xin lần trước. */
    st.ql = (gy.ql_tt === TANG_QL.cho || gy.ql_tt === TANG_QL.tu_choi) ? (gy.ql || '') : '';
    tangChon[px + d.name] = st;
  }
  function ve() {
    var o2 = document.getElementById(px + 'TgForm');
    if (!o2) return;
    tangVeForm(px, o2, cd, st, gy);
  }
  ve();
  tangTheoQl(px, d.name, gy, sauLuu);
  o.onclick = async function (ev) {
    var t = ev.target.closest('[data-tgl]');
    if (t) {
      var k = t.getAttribute('data-tgl');
      if (k !== st.loai) { st.loai = k; st.ma = ''; st.them = ''; }
      return ve();
    }
    t = ev.target.closest('[data-tgql]');
    if (t) { st.ql = t.getAttribute('data-tgql'); return ve(); }
    if (ev.target.closest('[data-tgqlmo]')) {
      var dsQl = (gy.ds_ql || []).map(function (q) { return { value: q.u, label: q.u_ten || q.u, phu: q.giai || '', tim: q.u }; });
      return sheet('Chọn quản lý duyệt', dsQl, st.ql, function (it) { st.ql = it.value; ve(); }, 'tim');
    }
    t = ev.target.closest('[data-tgm]');
    if (t) {
      st.ma = t.getAttribute('data-tgm');
      var r = (cd.ly_do_san || []).filter(function (x) { return x.ma === st.ma; })[0];
      /* Người nhận để trống thì lấy sẵn tên khách trên đơn. */
      if (r && r.can === 'nguoi' && !String(st.them || '').trim() && gy.khach) st.them = gy.khach;
      if (r && r.can !== 'nguoi' && st.them === gy.khach) st.them = '';
      return ve();
    }
    if (ev.target.closest('[data-tgchep]')) {
      var oi = document.getElementById(px + 'TgThem');
      st.them = ((oi && oi.value) ? oi.value.trim() + ' ' : '') + (gy.ghi_chu_pancake || '');
      return ve();
    }
    if (ev.target.id === px + 'TgLuu') {
      var thieu = tangThieu(cd, st, st.anh.length + (st.soAnhCu || 0), gy);
      if (thieu) return toast(thieu, 4500);
      busy(true);
      try {
        var kq = await api('vagabond.hang_tang.luu_tang', {
          name: d.name, ma_ly_do: st.ma, them: st.them || '',
          anh: st.anh.length ? JSON.stringify(st.anh) : '',
          ghi_chu: layGhiChu ? layGhiChu() : null,
          quan_ly: st.ql || '',
        });
        busy(false);
        delete tangChon[px + d.name];
        toast((kq.cau_thieu || []).length ? kq.cau_thieu[0]
          : (kq.ql_tt === TANG_QL.cho ? 'Đã gửi quản lý duyệt. Chưa giao hàng cho khách tới khi quản lý duyệt.'
            : 'Đã lưu và gửi giám đốc duyệt đơn tặng.'), 5000);
        if (sauLuu) sauLuu(kq);
      } catch (e) { busy(false); baoTin(errMsg(e), 'Chưa lưu đơn tặng'); }
    }
  };
  o.oninput = function (ev) {
    if (ev.target.id !== px + 'TgThem') return;
    st.them = ev.target.value;
    var thieu = tangThieu(cd, st, st.anh.length + (st.soAnhCu || 0), gy);
    var ot = document.getElementById(px + 'TgThieu');
    if (ot) { ot.textContent = thieu; ot.style.display = thieu ? 'block' : 'none'; }
    var nl = document.getElementById(px + 'TgLuu');
    if (nl) nl.style.opacity = thieu ? '.55' : '';
    var ox = document.getElementById(px + 'TgXem');
    if (ox) ox.textContent = tangSoanXem(cd, st);
  };
  o.onchange = function (ev) {
    if (ev.target.id !== px + 'TgAnh') return;
    var cac = Array.prototype.slice.call(ev.target.files || []);
    if (!cac.length) return;
    st.anh = [];
    var con = cac.length;
    cac.forEach(function (f) {
      var fr = new FileReader();
      fr.onload = function () {
        st.anh.push({ ten: f.name, noi_dung: String(fr.result || '') });
        if (!--con) ve();
      };
      fr.onerror = function () { if (!--con) ve(); };
      fr.readAsDataURL(f);
    });
  };
}

/* v838: đơn đang chờ quản lý thì hỏi lại mỗi 10 giây; quản lý bấm xong thì vẽ lại màn (khối
   chuyển xanh hoặc đỏ). Dừng khi khối không còn trên màn hay đã có quyết định. Một bộ hẹn
   giờ cho mỗi khối, mở lại màn không chồng thêm. */
function tangTheoQl(px, name, gy, sauLuu) {
  var k = px + name;
  if (tangHoiQl[k]) { clearInterval(tangHoiQl[k]); delete tangHoiQl[k]; }
  if (!gy || gy.ql_tt !== TANG_QL.cho) return;
  /* Codex #813: gắn lượt hỏi với ĐÚNG thẻ đơn đang mở (node), không chỉ với ID: đóng đơn A
     rồi mở đơn B cùng ID thẻ thì lượt của A dừng, không gọi sauLuu của A trên màn B. */
  var the = document.getElementById(px + 'TgForm'), hen;
  function conThe() {
    var nay = document.getElementById(px + 'TgForm');
    if (nay && !the) the = nay;
    return !!nay && nay === the && tangHoiQl[k] === hen;
  }
  function dung() { clearInterval(hen); if (tangHoiQl[k] === hen) delete tangHoiQl[k]; }
  hen = tangHoiQl[k] = setInterval(async function () {
    if (!conThe()) { dung(); return; }
    var r;
    try { r = await api('vagabond.hang_tang.ql_trang_thai', { name: name }); } catch (e) { return; }
    if (!conThe()) { dung(); return; }
    if (!r || r.ql_tt === TANG_QL.cho) return;
    dung();
    toast(r.ql_tt === TANG_QL.duyet ? 'Quản lý đã duyệt, giao hàng cho khách được.' : 'Quản lý đã trả lời đơn tặng.', 5000);
    delete tangChon[k];
    if (sauLuu) sauLuu(r);
  }, 10000);
}
