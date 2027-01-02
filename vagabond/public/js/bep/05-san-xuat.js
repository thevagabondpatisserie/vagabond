/* ---------- 12. Tra ton kho ---------- */
/* v513 (anh Viet 20/09/2026): may chu tra mot lan du loai hang, anh mon, lo
   can han, ton am; man co chip loc, sap xep, va bam vao mot ma thi thay ma do
   nam o kho nao, lo nao het han ngay nao. Nguon: vagabond.tra_ton. */
var stk = { wh: 'Kho tổng 307 - TV', q: '', chip: '', sap: 'ten', d: null };
var STK_SAP = [['ten', 'A-Z'], ['nhieu', 'Tồn nhiều'], ['it', 'Tồn ít']];
function stkIcon(loai) { return { bao_bi: '🛍️', ccdc: '🧰', nguyen_lieu: '🥚', btp: '🥣', thanh_pham: '🎂' }[loai] || '📦'; }
function stkAnh(x, size) {
  var s = size || 44;
  return x.anh
    ? '<img src="' + h(x.anh) + '" loading="lazy" style="width:' + s + 'px;height:' + s + 'px;object-fit:cover;border-radius:10px;flex:none;border:1px solid #e5e7eb;background:#f4f5f8">'
    : '<div style="width:' + s + 'px;height:' + s + 'px;border-radius:10px;flex:none;background:#f4f5f8;display:flex;align-items:center;justify-content:center;font-size:' + Math.round(s * 0.5) + 'px">' + stkIcon(x.loai) + '</div>';
}
function stkTag(x) {
  var t = [];
  if (x.ton < 0) t.push('<span class="st r">Tồn âm</span>');
  if (x.qua_han) t.push('<span class="st r">' + x.qua_han + ' lô quá hạn</span>');
  else if (x.can_han) t.push('<span class="st w">' + x.can_han + ' lô cận hạn</span>');
  return t.length ? '<div style="margin-top:4px;display:flex;gap:6px;flex-wrap:wrap">' + t.join('') + '</div>' : '';
}
async function stkTai() {
  stk.d = await api('vagabond.tra_ton.ton_kho', { kho: stk.wh, tim: stk.q, chip: stk.chip, sap: stk.sap });
}
async function scrStock() {
  frame('Tra tồn kho', '<div class="emp"><div class="e1">⏳</div></div>');
  try { await stkTai(); }
  catch (e) { frame('Tra tồn kho', '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>'); return; }
  function draw() {
    var d = stk.d || {}, dem = d.dem || {};
    var chips = '<div class="chip' + (stk.chip === '' ? ' on' : '') + '" data-sc="">Tất cả <b>' + (dem[''] || 0) + '</b></div>' +
      (d.loai || []).map(function (l) {
        if (!dem[l.ma] && l.ma === 'khac') return '';
        return '<div class="chip' + (stk.chip === l.ma ? ' on' : '') + '" data-sc="' + l.ma + '">' + l.icon + ' ' + h(l.ten) + ' <b>' + (dem[l.ma] || 0) + '</b></div>';
      }).join('') +
      (dem.can_han ? '<div class="chip' + (stk.chip === 'can_han' ? ' on' : '') + '" data-sc="can_han" style="border-color:#fcd34d;color:#92400e">⏰ Cận hạn <b>' + dem.can_han + '</b></div>' : '') +
      (dem.am ? '<div class="chip' + (stk.chip === 'am' ? ' on' : '') + '" data-sc="am" style="border-color:#fca5a5;color:#b3261e">⚠ Tồn âm <b>' + dem.am + '</b></div>' : '');
    var sap = STK_SAP.map(function (s) {
      return '<span data-ss="' + s[0] + '" style="cursor:pointer;padding:4px 10px;border-radius:999px;font-size:12.5px;' + (stk.sap === s[0] ? 'background:#05323C;color:#fff' : 'background:#eef0f4;color:#4a5061') + '">' + s[1] + '</span>';
    }).join('');
    var ds = d.ds || [];
    var b = frame('Tra tồn kho',
      '<div class="card"><div class="fld" data-w><div class="fi">🏬</div><div class="ft"><div class="fl">Kho</div>' +
      '<div class="fv">' + h(shortWh(stk.wh)) + '</div></div><div class="fc">&#8250;</div></div></div>' +
      srchBox('sq', 'Tìm tên hoặc mã hàng', stk.q, true) +
      locGonThe([{ ten: 'Loại hàng', tap: stk.chip, html: '<div class="chips">' + chips + '</div>' }]) +
      '<div style="display:flex;align-items:center;gap:8px;margin:-2px 0 9px;flex-wrap:wrap">' +
      '<div style="font-size:12.5px;color:#0f766e;background:#ccfbf1;border-radius:8px;padding:7px 11px;flex:1;min-width:0;line-height:1.5">📊 ' + h(d.tom_tat || '') + (d.dang_loc ? '<div style="color:#5a6070;margin-top:2px">Cả kho: ' + h(d.tom_tat_kho || '') + '</div>' : '') + '</div>' +
      '<div style="display:flex;gap:6px">' + sap + '</div></div>' +
      (ds.length ? '<div class="lst">' + ds.map(function (x) {
        return '<div class="li" data-sm="' + h(x.ma) + '">' + stkAnh(x) + '<div class="lt"><div class="l1">' + h(x.ten) + '</div>' +
          '<div class="l2">' + h(x.ma) + (x.nhom ? ' · ' + h(x.nhom) : '') + '</div>' + stkTag(x) + '</div>' +
          '<div style="text-align:right;flex:none"><div class="amt"' + (x.ton < 0 ? ' style="color:#b3261e"' : '') + '>' + num(x.ton) + '</div>' +
          '<div class="l2">' + h(x.dvt) + '</div>' +
          (d.xem_gia_tri && x.gia_tri ? '<div class="l2" style="color:#98a2b3">' + money(x.gia_tri) + ' đ</div>' : '') + '</div></div>';
      }).join('') + '</div>' +
        (d.tong_dong > ds.length ? '<div style="text-align:center;font-size:12px;color:#98a2b3;padding:10px">Đang hiện ' + ds.length + ' trên ' + d.tong_dong + ', gõ ô tìm để thu hẹp</div>' : '')
        : '<div class="emp"><div class="e1">📦</div><div class="e2">' + (stk.q || stk.chip ? 'Không có mã nào khớp' : 'Kho này chưa có tồn') + '</div></div>'));
    var sq = document.getElementById('sq');
    var tm = null;
    sq.oninput = function () {
      stk.q = sq.value; clearTimeout(tm);
      tm = setTimeout(async function () {
        var v = stk.q;
        try { await stkTai(); } catch (e) { return; }
        if (stk.q !== v) return;
        draw();
      }, 250);
    };
    document.getElementById('sqscan').onclick = async function () {
      var code = await scanBarcode();
      if (!code) return;
      busy(1);
      var ic = null;
      try { ic = await itemByBarcode(code); } catch (e) { }
      busy(0);
      stk.q = ic || code;
      if (!ic) toast('Không tìm thấy hàng hoá có mã vạch này');
      try { await stkTai(); } catch (e) { }
      draw();
    };
    b.onclick = async function (e) {
      if (e.target.closest('[data-w]')) return sheet('Chọn kho', whOpts(), stk.wh, async function (o) { stk.wh = o.value; stk.q = ''; stk.chip = ''; scrStock(); }, true);
      /* Doi chip hay sap xep: tai lai xong MOI nhan; tai hong thi tra lai
         lua chon cu va bao loi, khong ve danh sach cu duoi chip moi (Codex #350). */
      var c = e.target.closest('[data-sc]');
      if (c) return stkDoi('chip', c.getAttribute('data-sc'), draw);
      var s = e.target.closest('[data-ss]');
      if (s) return stkDoi('sap', s.getAttribute('data-ss'), draw);
      var m = e.target.closest('[data-sm]');
      if (m) return stkChiTiet(m.getAttribute('data-sm'));
    };
  }
  draw();
}
async function stkDoi(khoa, gia_tri, draw) {
  var cu = stk[khoa];
  stk[khoa] = gia_tri;
  busy(1);
  try { await stkTai(); }
  catch (e) { stk[khoa] = cu; busy(0); toast(errMsg(e) || 'Không tải được tồn kho, giữ bộ lọc cũ.'); return; }
  busy(0);
  draw();
}
/* Mot ma nam o kho nao, lo nao het han ngay nao. */
async function stkChiTiet(ma) {
  busy(1);
  var d;
  try { d = await api('vagabond.tra_ton.chi_tiet_ma', { ma: ma }); }
  catch (e) { busy(0); return toast(errMsg(e) || 'Không đọc được chi tiết'); }
  busy(0);
  var tt = { qua_han: ['r', 'Quá hạn'], can_han: ['w', 'Cận hạn'] };
  var html = '<div style="display:flex;gap:12px;align-items:center;margin-bottom:12px">' + stkAnh(d, 64) +
    '<div style="min-width:0"><div style="font-size:16px;font-weight:700;line-height:1.3">' + h(d.ten) + '</div>' +
    '<div class="l2">' + h(d.ma) + (d.nhom ? ' · ' + h(d.nhom) : '') + '</div>' +
    '<div style="font-size:15px;margin-top:4px">Tổng: <b>' + num(d.tong) + '</b> ' + h(d.dvt) + '</div></div></div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin:6px 0 4px;font-weight:600">TỒN THEO KHO</div>' +
    (d.kho.length ? '<div class="lst">' + d.kho.map(function (k) {
      return '<div class="li" style="padding:10px 12px"><div class="lt"><div class="l1" style="font-size:14.5px">' + h(shortWh(k.kho)) + '</div></div>' +
        '<div class="amt" style="font-size:16px' + (k.sl < 0 ? ';color:#b3261e' : '') + '">' + num(k.sl) + '</div></div>';
    }).join('') + '</div>' : '<div class="l2">Không còn ở kho nào</div>') +
    (d.lo.length ? '<div style="font-size:12.5px;color:#6b7280;margin:12px 0 4px;font-weight:600">LÔ CÒN HÀNG (hạn gần trước)</div><div class="lst">' + d.lo.map(function (l) {
      var t = tt[l.tt];
      return '<div class="li" style="padding:10px 12px"><div class="lt"><div class="l1" style="font-size:14px">' + h(l.lo) + (t ? ' <span class="st ' + t[0] + '">' + t[1] + '</span>' : '') + '</div>' +
        '<div class="l2">' + h(shortWh(l.kho)) + (l.han ? ' · HSD ' + h(l.han) : ' · không có HSD') + '</div></div>' +
        '<div class="amt" style="font-size:16px">' + num(l.sl) + '</div></div>';
    }).join('') + '</div>' : '');
  stkSheetHtml('Chi tiết tồn', html);
}
/* Tam truot chi de xem, dong bang nut X hay cham ra ngoai. */
function stkSheetHtml(title, html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(title) + '</b><div class="x">&times;</div></div>' +
    '<div class="shl" style="padding:12px 14px calc(env(safe-area-inset-bottom,0px) + 16px)">' + html + '</div>';
  ov.appendChild(box); document.body.appendChild(ov);
  function close() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) close(); };
  box.querySelector('.x').onclick = close;
  return close;
}

/* ---------- 12b. Bang bep ---------- */
function isBep() { return hasRole('Bếp phó') || hasRole('Manufacturing User') || hasRole('Manufacturing Manager') || hasRole('System Manager'); }
function nowStamp() {
  var d = new Date(), p = function (n) { return ('0' + n).slice(-2); };
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());
}
var kit = { date: '', mine: 1 };

async function scrKitchen() {
  if (!kit.date) kit.date = today();
  var td = today();
  frame('Bảng bếp', '<div class="emp"><div class="e1">⏳</div></div>');

  var meBep = myKitchen();
  var docs = await getList('Material Request', {
    fields: ['name', 'schedule_date', 'set_warehouse', 'bo_phan_yeu_cau', 'nguoi_yeu_cau', 'trang_thai_bep', 'status', 'custom_bep_nhan', 'vgb_muc_dich'],
    filters: { material_request_type: 'Manufacture', docstatus: 1, schedule_date: kit.date },
    limit_page_length: 0, order_by: 'creation asc'
  });
  var tong = docs.length;
  if (meBep && kit.mine) docs = docs.filter(function (x) { return bepSeesRow(x.custom_bep_nhan); });
  var an = tong - docs.length;
  var late = [];
  try {
    var lt = await getList('Material Request', {
      fields: ['name', 'trang_thai_bep', 'custom_bep_nhan'],
      filters: { material_request_type: 'Manufacture', docstatus: 1, schedule_date: ['<', td] },
      limit_page_length: 0
    });
    late = lt.filter(function (x) { return x.trang_thai_bep !== 'Đã xong' && (!meBep || !kit.mine || bepSeesRow(x.custom_bep_nhan)); });
  } catch (e) { }

  var names = docs.map(function (d) { return d.name; });
  var lines = [];
  if (names.length) {
    lines = await getList('Material Request Item', {
      parent: 'Material Request',
      fields: ['name', 'parent', 'item_code', 'item_name', 'qty', 'uom', 'gio_can_lay', 'warehouse', 'bep_da_lam'],
      filters: { parent: ['in', names] }, limit_page_length: 0
    });
  }
  var byDoc = {}; docs.forEach(function (d) { byDoc[d.name] = d; });

  var groups = {}, order = [];
  lines.forEach(function (l) {
    var k = l.item_code + '|' + l.uom;
    if (!groups[k]) { groups[k] = { code: l.item_code, name: l.item_name || l.item_code, uom: l.uom, qty: 0, rows: [], gio: '99:99' }; order.push(k); }
    var g = groups[k];
    g.qty += (l.qty || 0);
    g.rows.push(l);
    var t = hm(l.gio_can_lay) || '99:99';
    if (t < g.gio) g.gio = t;
  });
  order.sort(function (a, b) {
    if (groups[a].gio !== groups[b].gio) return groups[a].gio < groups[b].gio ? -1 : 1;
    return groups[a].name.localeCompare(groups[b].name, 'vi');
  });
  function gDone(k) { return groups[k].rows.every(function (r) { return !!r.bep_da_lam; }); }
  function docDone(n) {
    var rs = lines.filter(function (l) { return l.parent === n; });
    return rs.length > 0 && rs.every(function (r) { return !!r.bep_da_lam; });
  }

  function draw() {
    var doneN = order.filter(gDone).length, allN = order.length;
    var pct = allN ? Math.round(doneN * 100 / allN) : 0;
    /* v952: hàng ngày gom thành chip ghi ngày đang xem; chip lọc bếp là nút bật tắt nên nằm ngay trên hàng. */
    var chips = [['prev', 'Hôm qua', addDays(td, -1)], ['td', 'Hôm nay', td], ['tm', 'Ngày mai', addDays(td, 1)]]
      .map(function (c) { return '<div class="chip' + (kit.date === c[2] ? ' on' : '') + '" data-d="' + c[2] + '">' + c[1] + '</div>'; }).join('') +
      '<div class="chip" data-pick>📅 Chọn ngày</div>', nutBep =
      (meBep ? '<div class="chip' + (kit.mine ? ' on' : '') + '" data-bep>' + (kit.mine ? '🧑‍🍳 ' + meBep : '👥 Tất cả bếp') + '</div>' : '');

    var warn = (late.length && kit.date === td) ?
      '<div class="kwn">⚠️ Còn ' + late.length + ' phiếu của những ngày trước chưa xác nhận xong. Bấm vào chip Hôm qua để xem.</div>' : '';
    if (meBep && kit.mine && an > 0) warn += '<div class="kwn" style="background:#E4F9FD;color:#05323C">Đang lọc phiếu gửi cho ' + h(meBep) + '. Còn ' + an + ' phiếu gửi cho bếp khác, bấm chip bên trên để xem tất cả.</div>';

    var body = '<div class="kbar">' + locGon([{ ten: 'Ngày làm', ngay: 1, mac: 1, chu: dmy(kit.date), html: '<div class="chips">' + chips + '</div>' }], { nut: nutBep }) + '</div>' + warn;

    if (!allN) {
      body += '<div class="emp"><div class="e1">🎂</div><div class="e2">Ngày ' + dmy(kit.date) + ' chưa có phiếu sản xuất nào</div></div>';
    } else {
      body += '<div class="card"><div class="kpg"><div class="kpt">ĐÃ LÀM ' + doneN + '/' + allN + ' MÓN &middot; TỔNG ' + docs.length + ' PHIẾU</div>' +
        '<div class="kpb"><i style="width:' + pct + '%"></i></div></div></div>';
      body += '<div class="sec">Cần làm - gộp theo món</div><div class="card">' +
        order.map(function (k) {
          var g = groups[k];
          var det = g.rows.map(function (r) {
            var d = byDoc[r.parent] || {};
            return (mrChup(d) ? '<b style="color:#111827;font-size:13px">Marketing chụp hình, không bán</b>' : h(shortWh(r.warehouse || d.set_warehouse))) + ' ' + num(r.qty) + (hm(r.gio_can_lay) ? ' lúc ' + hm(r.gio_can_lay) : '');
          }).join(' &middot; ');
          return '<div class="kc' + (gDone(k) ? ' on' : '') + '" data-g="' + h(k) + '">' +
            '<div class="ktk">&#10003;</div>' +
            '<div class="kb"><div class="kn">' + h(g.name) + '</div><div class="kd">' + det + '</div></div>' +
            '<div class="kq"><b>' + num(g.qty) + '</b><small>' + h(g.uom) + '</small></div></div>';
        }).join('') + '</div>';
      body += '<div class="sec">Phiếu trong ngày</div><div class="card"><div class="lst">' +
        docs.map(function (d) {
          var rs = lines.filter(function (l) { return l.parent === d.name; });
          var dn = rs.filter(function (r) { return !!r.bep_da_lam; }).length;
          var fin = d.trang_thai_bep === 'Đã xong';
          var rdy = !fin && rs.length > 0 && dn === rs.length;
          var cls = fin ? 'g' : (rdy ? 'b' : (dn ? 'w' : 'n'));
          var lbl = fin ? 'Đã giao' : (rdy ? 'Sẵn sàng giao' : (dn ? 'Đang làm ' + dn + '/' + rs.length : 'Chưa làm'));
          var whs = [];
          rs.forEach(function (r) { var w = shortWh(r.warehouse); if (w && whs.indexOf(w) < 0) whs.push(w); });
          var p2 = [d.name];
          if (d.bo_phan_yeu_cau) p2.push(d.bo_phan_yeu_cau);
          if (d.nguoi_yeu_cau) p2.push(d.nguoi_yeu_cau);
          return '<div class="li" data-n="' + h(d.name) + '"><div class="lt">' +
            '<div class="l1">' + (mrChup(d) ? 'Marketing' + mrChupNhan() : h(whs.join(', ') || shortWh(d.set_warehouse) || d.name)) + '</div>' +
            '<div class="l2">' + h(p2.join(' \u00b7 ')) + '</div></div>' +
            '<span class="st ' + cls + '">' + h(lbl) + '</span></div>';
        }).join('') + '</div></div>';
    }

    var ready = docs.filter(function (d) { return d.trang_thai_bep !== 'Đã xong' && docDone(d.name); });
    var b = frame('Bảng bếp ' + dmy(kit.date), body,
      ready.length ? { footer: '<button class="btn" id="kfin">Xác nhận đã giao ' + ready.length + ' phiếu</button>' } : {});

    b.onclick = async function (e) {
      var dc = e.target.closest('[data-d]');
      if (dc) { kit.date = dc.dataset.d; return scrKitchen(); }
      if (e.target.closest('[data-bep]')) { kit.mine = kit.mine ? 0 : 1; return scrKitchen(); }
      if (e.target.closest('[data-pick]')) {
        return pickDate(kit.date, function (v) { if (v) { kit.date = v; scrKitchen(); } }, 'Xem ngày khác');
      }
      var rw = e.target.closest('[data-n]');
      if (rw) return go(function () { return scrMRView(rw.dataset.n, TYPES.Manufacture); });
      var gc = e.target.closest('[data-g]');
      if (!gc) return;
      var k = gc.dataset.g, g = groups[k];
      if (!g) return;
      var want = gDone(k) ? 0 : 1;
      busy(1);
      try {
        for (var i = 0; i < g.rows.length; i++) {
          if ((g.rows[i].bep_da_lam ? 1 : 0) === want) continue;
          await api('frappe.client.set_value', { doctype: 'Material Request Item', name: g.rows[i].name, fieldname: { bep_da_lam: want } });
          g.rows[i].bep_da_lam = want;
        }
        if (want) {
          var ps = {};
          g.rows.forEach(function (r) { ps[r.parent] = 1; });
          for (var p in ps) {
            var dd = byDoc[p];
            if (dd && !dd.trang_thai_bep) {
              try { await api('frappe.client.set_value', { doctype: 'Material Request', name: p, fieldname: { trang_thai_bep: 'Đang làm' } }); dd.trang_thai_bep = 'Đang làm'; } catch (x2) { }
            }
          }
        }
      } catch (err) { toast(errMsg(err)); }
      busy(0);
      draw();
    };

    var fb = document.getElementById('kfin');
    if (fb) fb.onclick = async function () {
      if (!await confirmSheet('Xác nhận đã giao bánh?', 'Đánh dấu ' + ready.length + ' phiếu là đã làm xong và đã giao cho nơi nhận. Phiếu sẽ chuyển sang trạng thái Đã giao.', 'Xác nhận')) return;
      busy(1);
      try {
        for (var i = 0; i < ready.length; i++) {
          await api('frappe.client.set_value', {
            doctype: 'Material Request', name: ready[i].name,
            fieldname: { trang_thai_bep: 'Đã xong', bep_xong_luc: nowStamp(), bep_nguoi_xong: (S.me.full_name || S.user) }
          });
          ready[i].trang_thai_bep = 'Đã xong';
        }
        toast('Đã xác nhận ' + ready.length + ' phiếu');
      } catch (err) { toast(errMsg(err)); }
      busy(0);
      draw();
    };
  }
  draw();
}

/* ---------- 12c. Lenh san xuat ---------- */
var WOST = {
  'Draft': 'Nháp', 'Submitted': 'Đã duyệt', 'Not Started': 'Chưa bắt đầu', 'In Process': 'Đang làm',
  'Completed': 'Đã xong', 'Stopped': 'Đã dừng', 'Closed': 'Đã đóng', 'Cancelled': 'Đã huỷ'
};
var WODONE = ['Completed', 'Stopped', 'Closed', 'Cancelled'];
var mfg = { src: '', fg: '', tab: 'open', bep: '', han: '', mon: '' };
/* Nhung the mon dang xo ra o man danh sach lenh, giu theo ma mon de
   ve lai man khong dong het cac the bep vua mo. */
var mfgMo = {};
/* q là từ khoá ô tìm, seq chặn phản hồi về ngược thứ tự, dangGui chặn bấm
   lặp nút tạo, dangThem khoá từng mã đang được thêm, phien là số lần mở màn
   để phản hồi của lần mở cũ không vẽ đè lần mở mới (#206). */
var mfgN = { horizon: 0, rows: null, q: '', seq: 0, tmr: null, dangGui: 0, dangThem: {}, phien: 0 };
var mfgD = null;
var mfgL = null;

function whFind() {
  var a = Array.prototype.slice.call(arguments);
  for (var i = 0; i < S.wh.length; i++) {
    var lw = S.wh[i].toLowerCase(), ok = 1;
    for (var j = 0; j < a.length; j++) { if (lw.indexOf(String(a[j]).toLowerCase()) < 0) { ok = 0; break; } }
    if (ok) return S.wh[i];
  }
  return '';
}
function mfgKey() {
  var bp = (S.me.bo_phan || '').toLowerCase();
  if (bp.indexOf('baker') >= 0) return 'baker';
  if (bp.indexOf('pastry') >= 0) return 'pastry';
  if (bp.indexOf('lab') >= 0) return 'lab';
  return '';
}
function mfgInitWh() {
  try {
    if (!mfg.src) mfg.src = localStorage.getItem('vgb_mfg_src') || '';
    if (!mfg.fg) mfg.fg = localStorage.getItem('vgb_mfg_fg') || '';
    if (mfg.nguon_tay == null) mfg.nguon_tay = localStorage.getItem('vgb_mfg_nguon_tay') === '1' ? 1 : 0;
  } catch (e) { }
  if (S.wh.indexOf(mfg.src) < 0) mfg.src = '';
  if (S.wh.indexOf(mfg.fg) < 0) mfg.fg = '';
  var k = mfgKey();
  if (k && !mfgQuanLy()) {
    var hopLe = mfgWhOpts().map(function (o) { return o.value; });
    if (hopLe.length && hopLe.indexOf(mfg.src) < 0) mfg.src = '';
    if (hopLe.length && hopLe.indexOf(mfg.fg) < 0) mfg.fg = '';
  }
  if (!mfg.src) mfg.nguon_tay = 0;
  if (!mfg.src) mfg.src = (k && whFind(k, 'nguyên liệu')) || whFind('pastry', 'nguyên liệu') || whFind('nguyên liệu') || S.wh[0] || '';
  if (!mfg.fg) mfg.fg = (k && whFind(k, 'thành phẩm')) || whFind('pastry', 'thành phẩm') || whFind('thành phẩm') || S.wh[0] || '';
}
function mfgSaveWh() { try { localStorage.setItem('vgb_mfg_src', mfg.src); localStorage.setItem('vgb_mfg_fg', mfg.fg); localStorage.setItem('vgb_mfg_nguon_tay', mfg.nguon_tay ? '1' : '0'); } catch (e) { } }
function mfgShift() { var hh = (new Date()).getHours(); return hh < 12 ? 'Sáng' : (hh < 18 ? 'Chiều' : 'Đêm'); }
function mfgArea() { var k = mfgKey(); return k === 'baker' ? 'Bếp Baker' : (k === 'pastry' ? 'Bếp Pastry' : (k === 'lab' ? 'Sonneto Lab' : '')); }

async function inChunks(arr, n, fn) {
  var out = [];
  for (var i = 0; i < arr.length; i += n) {
    var r = await fn(arr.slice(i, i + n));
    if (r && r.length) out = out.concat(r);
  }
  return out;
}
function pad2(n) { return ('0' + n).slice(-2); }
function hmOf(d) { return pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':00'; }
function ymdOf(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
async function freshOf(codes) {
  /* Mon may tu lam phan THIEU khi hoan tat mon cha. CHI mon giu ton co cong
     thuc: tu 25/08/2026 ban thanh pham phantom (is_stock_item = 0) tu no trong
     lenh cha, tao lenh con cho no thi phieu kho chan "is not a stock Item",
     lenh con nam lai thanh rac (ra soat 03/09/2026).
     v648 (anh Viet chot 11/11/2026, phuong an C): ngoai mon lam tuoi, may tu
     lam ca ruot banh cap 1, banh khuon cap 2 con thieu ton, de bep chi bam
     Hoan tat mon chinh. May chu quyet mon nao (kho_san_xuat.mon_tu_lam: mot
     nguon voi luat chang), app khong tu suy. */
  var m = {};
  if (!codes || !codes.length) return m;
  var ds = await inChunks(codes, 80, async function (lot) {
    return (await api('vagabond.kho_san_xuat.mon_tu_lam', { ma: JSON.stringify(lot) })) || [];
  });
  ds.forEach(function (c) { m[c] = 1; });
  return m;
}
/* Me nao cua lenh nay con dung duoc. THUAN.

   `cacMe` xep me moi nhat len truoc, `daGhiSo` la cac me DA bi tru tren mot
   phieu kho da ghi so. Tra ve me moi nhat chua ghi so, khong co thi tra ve
   chuoi rong de ben goi tu lam me moi. */
function mfgMeChuaGhiSo(cacMe, daGhiSo) {
  var xong = {};
  (daGhiSo || []).forEach(function (t) { if (t) xong[t] = 1; });
  var ds = cacMe || [];
  for (var i = 0; i < ds.length; i++) { if (ds[i] && !xong[ds[i]]) return ds[i]; }
  return '';
}
/* Truoc 04/09/2026 ham nay tra ve me MOI NHAT cua lenh, bat ke me do da nam
   tren phieu kho ghi so hay chua. Lenh hoan tat lam hai lan vi the dung lai
   dung mot me: banh ra lo chieu mang ngay san xuat, gio va han dung cua me
   lam ban sang, ma hai me that gop thanh mot so lo nen truy vet mat duong.
   Nay chi nhan me chua tung bi tru tren so. */
async function mfgBatchOf(woName) {
  if (!woName) return '';
  var ten = [];
  try {
    var r = await getList('Batch', { fields: ['name'], filters: { custom_lenh_san_xuat: woName }, order_by: 'creation desc', limit_page_length: 20 });
    ten = r.map(function (x) { return x.name; });
  } catch (e) { return ''; }
  if (!ten.length) return '';
  try {
    var d = await getList('Stock Entry Detail', { parent: 'Stock Entry', fields: ['batch_no'], filters: { parenttype: 'Stock Entry', batch_no: ['in', ten], docstatus: 1 }, limit_page_length: 0 });
    return mfgMeChuaGhiSo(ten, d.map(function (x) { return x.batch_no; }));
  } catch (e) {
    /* Hoi khong duoc (mang rot, hoac tai khoan bep khong doc duoc bang
       dong phieu kho) thi GIU NEP CU: tra ve me moi nhat. Tra ve rong o
       day la moi lan bam lai de ra mot me moi, tem da dan tren banh se
       khong con khop voi me ghi so - hong nang hon cai dang sua. */
    return ten[0];
  }
}
async function bomOf(codes) {
  var m = {};
  if (!codes || !codes.length) return m;
  var rows = await inChunks(codes, 80, function (lot) {
    return getList('BOM', { fields: ['name', 'item', 'quantity', 'uom'], filters: { item: ['in', lot], docstatus: 1, is_active: 1, is_default: 1 }, limit_page_length: 0 });
  });
  rows.forEach(function (r) { if (!m[r.item]) m[r.item] = r; });
  return m;
}
async function stockOf(codes, wh) {
  var m = {};
  if (!codes || !codes.length || !wh) return m;
  var rows = await inChunks(codes, 80, function (lot) {
    return getList('Bin', { fields: ['item_code', 'actual_qty'], filters: { warehouse: wh, item_code: ['in', lot] }, limit_page_length: 0 });
  });
  rows.forEach(function (r) { m[r.item_code] = (m[r.item_code] || 0) + (r.actual_qty || 0); });
  return m;
}
/* Số còn phải làm của một lệnh: một nguồn cho mọi nơi (Codex #552 vòng 2).
   Hao hụt đã ghi cũng tính vào số kế hoạch, như ERPNext đóng lệnh khi
   produced_qty + process_loss_qty >= qty (kho_san_xuat.so_hoan_tat). Ai
   đọc lệnh để tính phần còn lại phải xin cả cột process_loss_qty. */
function mfgConLai(w) {
  return Math.max(0, r3((w.qty || 0) - (w.produced_qty || 0) - (w.process_loss_qty || 0)));
}
async function openWoQty(codes) {
  var m = {};
  if (!codes || !codes.length) return m;
  var rows = await inChunks(codes, 80, function (lot) {
    return getList('Work Order', { fields: ['production_item', 'qty', 'produced_qty', 'process_loss_qty', 'status'], filters: { docstatus: 1, production_item: ['in', lot] }, limit_page_length: 0 });
  });
  rows.forEach(function (w) {
    if (WODONE.indexOf(w.status) >= 0) return;
    var left = mfgConLai(w);
    if (left > 0) m[w.production_item] = (m[w.production_item] || 0) + left;
  });
  return m;
}
async function mfgLoadItem(code) {
  var m = await getList('Item', { fields: ['name', 'item_name', 'stock_uom', 'image', 'shelf_life_in_days', 'has_batch_no', 'custom_dieu_kien_bao_quan', 'custom_lam_tuoi', 'custom_han_dung_gio', 'custom_kho_nguyen_lieu_sx'], filters: { name: code }, limit_page_length: 1 });
  if (!m.length) throw new Error('Không tìm thấy hàng hoá ' + code);
  var it = m[0];
  var us = [];
  try {
    var conv = await getList('UOM Conversion Detail', { parent: 'Item', fields: ['uom', 'conversion_factor'], filters: { parent: code, parenttype: 'Item' }, limit_page_length: 60 });
    us = conv.map(function (c) { return { uom: c.uom, cf: c.conversion_factor }; });
  } catch (e) { }
  if (!us.some(function (u) { return u.uom === it.stock_uom; })) us.unshift({ uom: it.stock_uom, cf: 1 });
  it.uoms = us;
  return it;
}

/* --- o chon kho nguyen lieu / kho thanh pham dung chung cho ca phan he --- */
function mfgNguonCua(row) {
  return row.src || (!mfg.nguon_tay && row.kho_mac_dinh) || mfg.src;
}
function mfgWhCard(theoMon) {
  return '<div class="card">' +
    '<div class="fld" data-mw="src"><div class="fi">🧂</div><div class="ft"><div class="fl">Lấy nguyên liệu từ kho</div>' +
    '<div class="fv">' + h(theoMon && !mfg.nguon_tay ? 'Theo từng Món; chưa khai thì dùng ' + shortWh(mfg.src) : (theoMon && mfg.nguon_tay ? 'Kho chung do bạn chọn: ' : '') + (shortWh(mfg.src) || 'Chưa chọn')) + '</div></div><div class="fc">&#8250;</div></div>' +
    (theoMon && mfg.nguon_tay ? '<button class="btn gh" data-kho-theo-mon>Dùng lại kho đã khai trên Món</button>' : '') +
    /* v512 y 1 (anh Viet duyet 19/09/2026): bep KHONG chon kho thanh pham
       nua, may tu dat theo chang cua mon (may chu kho_dich_bat_buoc). Chi
       quan ly san xuat con o bam de doi khi can. */
    (mfgQuanLy()
      ? '<div class="fld" data-mw="fg"><div class="fi">🎂</div><div class="ft"><div class="fl">Nhập thành phẩm vào kho</div>' +
        '<div class="fv">' + h(shortWh(mfg.fg) || 'Chưa chọn') + '</div></div><div class="fc">&#8250;</div></div>'
      : '<div class="fld"><div class="fi">🎂</div><div class="ft"><div class="fl">Nhập thành phẩm vào kho</div>' +
        '<div class="fv">' + h(shortWh(mfg.fg) || 'Theo chặng của món') + ' <span style="font-size:12px;color:#98a2b3">(máy tự chọn theo chặng)</span></div></div></div>') +
    '</div>';
}
/* Kho cua bep nao thi bep do thay (anh Viet 21/08/2026). Truoc day o chon
   kho xo ra ca 14 kho, va 70 tren 75 lenh cua ca hai bep deu lap nham o
   kho Pastry. Nguoi thuoc mot bep chi con thay kho cua bep minh; quan ly
   (Giam doc, Manufacturing Manager, System Manager) van thay het de xu
   ca le. Bep chua khai bo phan cung thay het, vi chan nham nguoi con te
   hon cho chon rong. */
function mfgQuanLy() {
  return hasRole('System Manager') || hasRole('Giám đốc') || hasRole('Manufacturing Manager');
}
function mfgWhOpts() {
  var k = mfgKey();
  if (!k || mfgQuanLy()) return whOpts();
  var tu = k === 'baker' ? 'baker' : (k === 'pastry' ? 'pastry' : 'lab');
  var loc = whOpts().filter(function (o) {
    return String(o.value).toLowerCase().indexOf(tu) >= 0;
  });
  return loc.length ? loc : whOpts();
}
function mfgWhTap(e, redraw) {
  var t = e.target.closest('[data-mw]');
  if (!t) return false;
  var k = t.dataset.mw;
  sheet(k === 'src' ? 'Kho nguyên liệu' : 'Kho thành phẩm', mfgWhOpts(), mfg[k], function (o) {
    if (k === 'src') mfg.nguon_tay = 1;
    mfg[k] = o.value; mfgSaveWh(); redraw();
  }, true);
  return true;
}

/* --- o nhap so luong dang bottom sheet --- */
function qtySheet(title, label, def, uom) {
  return new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:12px">' + h(title) + '</div>' +
      '<div style="font-size:12px;color:#8a8f9c;margin-bottom:6px">' + h(label || '') + '</div>' +
      '<div class="qr"><div class="stp"><button data-m>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" id="qsv" value="' + (def || 0) + '">' +
      '<button data-p>+</button></div>' + (uom ? '<div class="uml">' + h(uom) + '</div>' : '') + '</div>' +
      '<button class="btn" data-y style="margin-top:14px">Xác nhận</button>' +
      '<button class="btn gh" data-n style="margin-top:9px">Huỷ</button></div>';
    document.body.appendChild(ov);
    var inp = ov.querySelector('#qsv');
    ov.onclick = function (e) {
      var t = e.target;
      if (t.hasAttribute && t.hasAttribute('data-m')) { inp.value = Math.max(0, r3((parseFloat(inp.value) || 0) - 1)); return; }
      if (t.hasAttribute && t.hasAttribute('data-p')) { inp.value = r3((parseFloat(inp.value) || 0) + 1); return; }
      if (t === ov || (t.hasAttribute && t.hasAttribute('data-n'))) { ov.remove(); res(null); return; }
      if (t.hasAttribute && t.hasAttribute('data-y')) { var v = parseFloat(inp.value) || 0; ov.remove(); res(v > 0 ? v : null); }
    };
    setTimeout(function () { try { inp.focus(); inp.select(); } catch (e) { } }, 150);
  });
}

/* --- tim hang hoa nhanh (dung cho khai nguyen lieu va them mon) --- */
function mfgPickItem(title, groups, onPick) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(title) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:10px 14px 6px;display:flex;gap:8px;align-items:center">' +
    '<input class="nt" id="mpq" placeholder="Gõ tên, hãng hoặc mã" style="height:46px;padding:0 12px;flex:1">' +
    '<button class="sbtn" id="mpsc" aria-label="Quét mã" style="width:46px;height:46px;flex:0 0 46px">&#128247;</button></div>' +
    '<div class="shl" style="min-height:170px"></div>';
  ov.appendChild(box); document.body.appendChild(ov);
  var lst = box.querySelector('.shl'), inp = box.querySelector('#mpq'), seq = 0, tmr = null;
  function close() { ov.remove(); }
  function msg(s) { lst.innerHTML = '<div class="emp" style="padding:34px 20px"><div class="e2">' + h(s) + '</div></div>'; }
  msg('Gõ để tìm hàng hoá');
  ov.onclick = function (e) { if (e.target === ov) close(); };
  box.querySelector('.x').onclick = close;
  async function run(q) {
    var my = ++seq;
    lst.innerHTML = '<div class="emp" style="padding:34px"><div class="e1">⏳</div></div>';
    var f = { disabled: 0, has_variants: 0 };
    if (groups && groups.length) f.item_group = ['in', groups];
    var res = [];
    try {
      /* v583: tim theo tung tu, bo dau, bo dau cau o may chu (timList). */
      res = await timList('Item', q, ['name', 'item_name'], {
        fields: ['name', 'item_name', 'stock_uom', 'image'], filters: f,
        limit_page_length: 60, order_by: 'item_name'
      });
    } catch (e) { }
    if (my !== seq) return;
    if (!res.length) return msg('Không tìm thấy hàng hoá');
    lst.innerHTML = res.map(function (it) {
      return '<div class="li" data-c="' + h(it.name) + '">' +
        (it.image ? '<img class="im" src="' + h(it.image) + '" loading="lazy">' : '<div class="im imp">🍰</div>') +
        '<div class="lt"><div class="l1">' + h(it.item_name) + '</div>' +
        '<div class="l2">Mã: ' + h(it.name) + ' &middot; ' + h(it.stock_uom) + '</div></div></div>';
    }).join('');
  }
  inp.oninput = function () {
    clearTimeout(tmr);
    var v = inp.value.trim();
    if (v.length < 2) return msg('Gõ ít nhất 2 ký tự');
    tmr = setTimeout(function () { run(v); }, 280);
  };
  lst.onclick = function (e) { var r = e.target.closest('[data-c]'); if (!r) return; close(); onPick(r.dataset.c); };
  box.querySelector('#mpsc').onclick = async function () {
    close();
    var code = await scanBarcode();
    if (!code) return;
    busy(1); var ic = null;
    try { ic = await itemByBarcode(code); } catch (e) { }
    busy(0);
    if (!ic) return toast('Không tìm thấy hàng hoá có mã vạch này');
    /* Codex #877: quét mã cũng phải nằm trong nhóm đã giới hạn (luật lõi công thức QT-32),
       không thì mã công cụ lọt qua đường quét dù ô tìm đã lọc. */
    if (groups && groups.length) {
      var ng = null;
      try { ng = ((await api('frappe.client.get_value', { doctype: 'Item', filters: { name: ic }, fieldname: 'item_group' })) || {}).item_group; } catch (e) { }
      if (groups.indexOf(ng) < 0) return toast('Mã vừa quét không thuộc nhóm được chọn ở đây');
    }
    onPick(ic);
  };
  setTimeout(function () { try { inp.focus(); } catch (e) { } }, 160);
}

/* ---------- 12c-1. Danh sach lenh san xuat ---------- */
/* Danh sach lenh san xuat.

   Anh Viet 30/08/2026, sau khi may tao ra 6 lenh cho 6 phieu YCSX cung mot
   mon Cane le: "nhin vao thi khong ro lenh nao voi lenh nao la dung cho
   phieu YCSX, ngay can banh, em can gan cac chip noi thong tin nay vao LSX
   khi tao. Hay co the gom lai nhung lenh san xuat chung 1 mon thi vao chung
   1 lenh, khi bam vao se thay nhung lenh con ben trong."

   Lam CA HAI, vi hai cai giai hai viec khac nhau:
   - Chip noi tra loi "lenh nay cua phieu nao, can ngay nao". Re, va can ca
     khi mon chi co dung mot lenh.
   - Gop the tra loi "sao mot mon lai ra sau dong". Chi bat khi mon do co
     tu hai lenh tro len; mon mot lenh van la mot hang phang, khong bat bep
     mo them mot lop chi de thay dung mot dong ben trong.

   Ca danh sach doc trong MOT vong goi `ds_lenh`, va cac chip loc loc ngay
   tren mang da co. Bep nhap 40-50 phieu mot ngay nen moi vong goi thua la
   mot nhip cho thua. */
/* v649: dòng số lượng của một thẻ lệnh, nằm dưới tên món (không còn cột phải).
   "0 Cái / 9 Cái" cỡ chữ thường, đậm, không xuống dòng; nhãn trạng thái đứng
   cạnh. THUẦN, ca kiểm dựng cả trang bằng gia_lap_trang.js. */
function mfgDongSo(so, nhan) {
  return '<div class="lso"><b class="lsq">' + so + '</b>' + (nhan || '') + '</div>';
}

async function scrMfgList() {
  await loadMasters();
  mfgInitWh();
  frame('Lệnh sản xuất', '<div class="emp"><div class="e1">⏳</div></div>');
  var kq = { lenh: [], nhom: [], cac_bep: [] };
  try { kq = await api('vagabond.ke_hoach_sx.ds_lenh', {}); }
  catch (e) { toast(errMsg(e), 6000); }
  var all = kq.lenh || [];

  function hopLe(w) {
    if (!locQua(mfg.tab, function (k) {
      return k === 'open' ? !w.xong : k === 'chua' ? !w.xong && !(w.so_da > 0) : k === 'dang' ? !w.xong && w.so_da > 0 : k === 'done' ? w.trang_thai === 'Completed' : true;
    })) return false;
    if (!locKhop(mfg.bep, w.bep)) return false;
    if (!locQua(mfg.han, function (k) {
      return k === 'qua' ? w.ngay_can && w.ngay_can < today() && !w.xong : k === 'nay' ? w.ngay_can === today() : w.thieu && w.thieu.length;
    })) return false;
    if (mfg.mon && w.ma_mon !== mfg.mon) return false;
    return true;
  }
  function noiChip(w) {
    /* Chip "Thieu nguyen lieu" doc duoc TRUOC luc bam (anh Viet 31/08/2026,
       y so 4), de bep khong bam hoan thanh roi moi bi may chan. */
    var them = (w.thieu && w.thieu.length)
      ? '<i class="q">⚠️ Thiếu ' + w.thieu.length + ' nguyên liệu</i>' : '';
    if ((!w.chip || !w.chip.length) && !them) return '';
    var qua = w.ngay_can && w.ngay_can < today() && !w.xong;
    return '<div class="noi">' + them + (w.chip || []).map(function (c) {
      var cls = '';
      if (c.indexOf('Cần ') === 0) cls = qua ? ' class="q"' : ' class="d"';
      return '<i' + cls + '>' + h(c) + '</i>';
    }).join('') + '</div>';
  }
  function mauTt(w) {
    if (w.trang_thai === 'Completed') return 'g';
    if (w.trang_thai === 'Stopped' || w.trang_thai === 'Closed') return 'n';
    return (w.so_da > 0) ? 'w' : 'b';
  }
  function coLam(w) { return !w.xong && (w.so_can - w.so_da) > 0.0001; }
  /* v649 (anh Việt 11/11/2026, ảnh màn Lệnh sản xuất "xô lệch quá thể"): số
     "0 Cái / 24 Cái" chữ to nằm cột phải ép tên món còn một nửa bề ngang, tên
     xuống ba dòng, mã lệnh gãy dòng, chip Thiếu nguyên liệu bị cắt. Nay hàng
     chỉ còn ba cột: ảnh, nội dung, nút ✓; số lượng và trạng thái xuống một
     dòng riêng dưới tên (mfgDongSo). */
  function hangLenh(w, con) {
    return '<div class="li lm" data-n="' + h(w.ten) + '">' +
      (con ? '' : anhMon(w.anh)) +
      '<div class="lt"><div class="l1">' + h(con ? w.ten : (w.ten_mon || w.ma_mon)) + '</div>' +
      '<div class="l2">' + h(con ? '' : w.ten + ' · ') + h(dmy(w.ngay_lam)) + '</div>' +
      mfgDongSo(kl(w.so_da, w.dvt) + ' / ' + kl(w.so_can, w.dvt),
        '<span class="st ' + mauTt(w) + '">' + h(w.ten_trang_thai) + '</span>') +
      noiChip(w) + '</div>' +
      '<button class="lok" aria-label="Hoàn tất lệnh" data-ok="' + h(w.ten) + '"' + (coLam(w) ? '' : ' disabled') + '>✓</button></div>';
  }
  function theGop(g) {
    var mo = !!mfgMo[g.ma_mon];
    var conLai = g.so_can - g.so_da;
    return '<div class="lgop"><div class="li lm" data-g="' + h(g.ma_mon) + '">' +
      anhMon(g.anh) +
      '<div class="lt"><div class="l1">' + h(g.ten_mon) + '</div>' +
      '<div class="l2">' + g.so_lenh + ' lệnh · còn ' + kl(Math.max(0, conLai), g.dvt) + '</div>' +
      mfgDongSo(kl(g.so_da, g.dvt) + ' / ' + kl(g.so_can, g.dvt),
        '<span class="lsl">' + (mo ? 'Thu lại' : 'Xem ' + g.so_lenh + ' lệnh') + '</span>') +
      noiChip({ chip: gopChip(g), ngay_can: g.ngay_can, xong: 0 }) + '</div>' +
      '<button class="lok" aria-label="Hoàn tất các lệnh của món" data-gok="' + h(g.ma_mon) + '"' + (conLai > 0.0001 ? '' : ' disabled') + '>✓</button></div>' +
      (mo ? '<div class="lcon">' + g.con.map(function (c) { return hangLenh(c, 1); }).join('') +
        '<button class="btn gh" data-gin="' + h(g.ma_mon) + '" style="margin-top:2px">🖨️ In tem cả ' + g.so_lenh + ' lệnh</button></div>' : '') +
      '</div>';
  }
  function gopChip(g) {
    var ra = (g.ycsx || []).slice(0, 2);
    var du = (g.ycsx || []).length - 2;
    if (du > 0) ra.push('và ' + du + ' phiếu nữa');
    if (g.ngay_can) ra.push('Cần ' + dmy(g.ngay_can));
    return ra;
  }

  function draw() {
    var f = all.filter(hopLe);
    var nhom = mfgGomMon(f);
    var cTt = [['open', 'Đang làm'], ['chua', 'Chưa bắt đầu'], ['dang', 'Làm dở'],
    ['done', 'Đã xong'], ['all', 'Tất cả']].map(function (c) {
      return '<div class="chip' + (mfg.tab === c[0] ? ' on' : '') + '" data-t="' + c[0] + '">' + c[1] + '</div>';
    }).join('');
    var veLoc = function (ds) {
      return ds.map(function (c) {
        var on = (c[0] === 'bep') ? (mfg.bep === c[1]) : (mfg.han === c[1]);
        return '<div class="chip' + (on ? ' on' : '') + '" data-f' + c[0] + '="' + h(c[1]) + '">' + h(c[2]) + '</div>';
      }).join('');
    };
    var cBep = veLoc([['bep', '', 'Mọi bếp']].concat((kq.cac_bep || []).map(function (b) { return ['bep', b.ma, b.ten]; })));
    /* Bấm lại chip hạn đang chọn là bỏ lọc, nên hàng này không có chip "tất cả". */
    var cHan = veLoc([['han', 'qua', '⏰ Quá hạn'], ['han', 'nay', '📅 Cần hôm nay'], ['han', 'thieu', '⚠️ Thiếu nguyên liệu']]);

    /* Dang loc theo mot mon (vua quet ma) thi hien mot chip rieng, bam la
       bo loc. Khong co no thi bep quet nham mot mon roi khong hieu vi sao
       danh sach trong tron. */
    var cMon = mfg.mon
      ? '<div class="chip on" data-xmon="1">✕ Chỉ món ' + h(mfg.mon) + '</div>' : '';
    var body =
      '<div class="row2" style="margin-bottom:12px">' +
      '<button class="btn gh" id="mNoBom">🧾 Món chưa có công thức</button>' +
      '<button class="btn gh" id="mQuet">📷 Quét mã mẻ</button></div>' +
      locGonThe([{ ten: 'Trạng thái', tap: mfg.tab, html: '<div class="chips">' + cTt + '</div>' }, { ten: 'Bếp', tap: mfg.bep, html: '<div class="chips">' + cBep + '</div>' },
        { ten: 'Hạn', chon: 1, tap: mfg.han, html: '<div class="chips">' + cHan + '</div>' }], { nut: cMon }) +
      (f.length ? '<div class="lst">' + nhom.map(function (g) {
        return g.gop ? theGop(g) : hangLenh(g.con[0], 0);
      }).join('') + '</div>'
        : '<div class="emp"><div class="e1">🏭</div><div class="e2">' +
        (all.length ? 'Không có lệnh nào khớp bộ lọc' : 'Chưa có lệnh sản xuất nào') + '</div></div>');

    var b = frame('Lệnh sản xuất', body, { fab: true, onFab: function () { mfgN.rows = null; go(scrMfgNew); } });
    b.onclick = function (e) {
      var ok = e.target.closest('[data-ok]');
      if (ok) { if (!ok.disabled) mfgHoanTatNhanh(ok.dataset.ok, all, draw); return; }
      /* Nut cua the cha phai bat TRUOC [data-g], khong thi bam ✓ chi lam
         the xo ra chu khong ghi so gi ca. */
      var gok = e.target.closest('[data-gok]');
      if (gok) {
        if (!gok.disabled) {
          var gg = nhom.filter(function (x) { return x.ma_mon === gok.dataset.gok; })[0];
          if (gg) mfgHoanTatNhom(gg, function () { go(scrMfgList, true); });
        }
        return;
      }
      var gin = e.target.closest('[data-gin]');
      if (gin) {
        var g2 = nhom.filter(function (x) { return x.ma_mon === gin.dataset.gin; })[0];
        if (g2) mfgInTemNhom(g2);
        return;
      }
      if (e.target.closest('[data-xmon]')) { mfg.mon = ''; return draw(); }
      var c = e.target.closest('[data-t]');
      if (c) { mfg.tab = c.dataset.t; return draw(); }
      var lo = e.target.closest('[data-fbep],[data-fhan]');
      if (lo) {
        var ho = lo.hasAttribute('data-fbep') ? 'bep' : 'han', v = lo.getAttribute('data-f' + ho);
        mfg[ho] = mfg[ho] === v ? '' : v;
        return draw();
      }
      var g = e.target.closest('[data-g]');
      if (g) { var k = g.dataset.g; mfgMo[k] = mfgMo[k] ? 0 : 1; return draw(); }
      var r = e.target.closest('[data-n]');
      if (r) { var nm = r.dataset.n; return go(function () { return scrMfgView(nm); }); }
    };
    document.getElementById('mQuet').onclick = async function () {
      var code = await scanBarcode();
      if (!code) return;
      busy(1);
      var r = null;
      try { r = await api('vagabond.ke_hoach_sx.tim_lenh', { ma: code }); }
      catch (err) { busy(0); return toast(errMsg(err), 6000); }
      busy(0);
      if (!r || !r.ok) return toast((r && r.ghi_chu) || 'Không tìm thấy gì với mã này', 6000);
      if (r.lenh) { toast(r.ghi_chu, 3500); return go(function () { return scrMfgView(r.lenh); }); }
      /* Khong ra duoc MOT lenh thi loc danh sach theo mon, va mo het bo loc
         trang thai ra: mon vua quet co the dang o tab khac, loc xong van
         trong tron thi bep tuong may hong. */
      mfg.mon = r.ma_mon || '';
      mfg.tab = 'all'; mfg.han = '';
      toast(r.ghi_chu, 5000);
      draw();
    };
    document.getElementById('mNoBom').onclick = function () {
      mfgPickItem('Chọn món cần làm', leavesUnder(['Bán ra', 'Sản xuất']), async function (code) {
        busy(1);
        try {
          var it = await mfgLoadItem(code);
          mfgD = { code: code, name: it.item_name || code, stock_uom: it.stock_uom, meta: it, qty: 1, mats: [], saveBom: 1 };
          go(scrMfgDeclare);
        } catch (err) { toast(errMsg(err)); } finally { busy(0); }
      });
    };
  }
  draw();
}

/* Gom theo mon NGAY TREN MANG DA LOC.

   Khong dung san `kq.nhom` cua may chu: cai do gom tren ca danh sach, con
   bep dang nhin qua bo loc. Loc "qua han" ra ba lenh ma the cha van keu
   "5 lenh" thi con so tren the noi doi.

   Cung mot luat voi `gom_lenh_theo_mon` ben Python: mon chi mot lenh thi
   khong gop. */
function mfgGomMon(ds) {
  var m = {}, thu_tu = [];
  (ds || []).forEach(function (w) {
    var k = w.ma_mon || w.ten;
    if (!m[k]) {
      m[k] = {
        ma_mon: k, ten_mon: w.ten_mon || k, anh: w.anh || '', dvt: w.dvt || '',
        so_can: 0, so_da: 0, ngay_can: '', ycsx: [], con: []
      };
      thu_tu.push(k);
    }
    var o = m[k];
    if (!o.anh && w.anh) o.anh = w.anh;
    o.so_can = r3(o.so_can + (w.so_can || 0));
    o.so_da = r3(o.so_da + (w.so_da || 0));
    if (w.ngay_can && (!o.ngay_can || w.ngay_can < o.ngay_can)) o.ngay_can = w.ngay_can;
    (w.ycsx || []).forEach(function (y) { if (y && o.ycsx.indexOf(y) < 0) o.ycsx.push(y); });
    o.con.push(w);
  });
  return thu_tu.map(function (k) {
    var o = m[k];
    o.so_lenh = o.con.length;
    o.gop = o.con.length > 1 ? 1 : 0;
    return o;
  });
}

/* Nut ✓ ngay tren hang: bam mot phat la ra o nhap so.

   Khai de nghi cat bot thao tac, anh Viet 30/08/2026: "anh muon chi can
   nhap so roi bam hoan thanh la xong". Truoc day phai mo phieu ra roi moi
   thay nut Hoan tat, tuc hai lan cham va mot lan cho tai trang.

   Lenh con NHAP thi may tu ghi so truoc khi hoan tat. Ghi so mot lenh la
   viec tien toi, khong phai sua du lieu cu, nen khong hoi lai. */
async function mfgHoanTatNhanh(ten, all, veLai) {
  busy(1);
  var d = null;
  try { d = await mfgDocLenh(ten); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  var goc = (all || []).filter(function (x) { return x.ten === ten; })[0] || {};
  var xong = 0;
  /* `mfgHoanTatMot` nem loi len de che do chay theo lo con dem duoc lenh
     nao hong. Duong mot lenh da toast loi roi nen o day chi can nuot. */
  try { xong = await mfgChayHoanTat(d, goc.cac_dvt || null); } catch (e2) { return; }
  if (xong === 'lai') return go(scrMfgList, true);
  if (xong && veLai) veLai();
}

/* ---------- 12c-2. Tao lenh: gop nhu cau tu cac phieu yeu cau ---------- */
/* ================= Ô TÌM MÓN KHI TẠO LỆNH SẢN XUẤT (#206) =================

   Khải nêu 06/09/2026: màn tạo lệnh đang trải hết mọi món đang cần ra màn
   hình, bếp phải cuộn rất lâu mới tìm được món mình muốn làm. Đề nghị có ô
   tìm để gọi món ra, thay vì đọc cả danh sách.

   Cách dùng mới: màn chính CHỈ hiện những món bếp ĐÃ THÊM. Muốn thêm thì gõ
   vào ô tìm hoặc quét mã. Nhu cầu sản xuất không biến mất, nó thành NGUỒN
   GỢI Ý trong kết quả tìm, vẫn mang đủ phòng ban cần, đã có lệnh, tồn thành
   phẩm và số lượng dự kiến. Món nào không nằm trong nhu cầu thì tìm tiếp trên
   danh mục hàng hoá, và thêm được như thường. Bản cũ đã có nút "Thêm món
   ngoài phiếu yêu cầu" mở một tấm tìm riêng; bản này đưa việc tìm lên ngay
   màn chính và giữ nút cũ làm đường phụ.

   Năm phép dưới đây là PHÉP THUẦN, không chạm DOM và không gọi mạng, để bộ
   ca kiểm hành vi chạy thật được chúng. */

/* Bỏ dấu tiếng Việt để gõ "banh su" vẫn ra "Bánh Su". Dùng lại cách của
   mvKhongDau bên màn khách hàng, không chế thêm một bản khác. */
function mfgKhongDau(s) {
  s = String(s || '').toLowerCase();
  try { s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, ''); } catch (e) { }
  return s.replace(/\u0111/g, 'd');
}

/* Món có khớp từ khoá không: khớp theo TÊN hoặc theo MÃ, không dấu, không
   phân biệt hoa thường. Từ khoá nhiều chữ thì phải khớp ĐỦ các chữ, để gõ
   "su kem" ra đúng món chứ không ra mọi món có chữ "kem". */
function mfgKhopMon(mon, tuKhoa) {
  /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */ 
  return vgbKhop([mon && mon.name, mon && mon.code], tuKhoa);
}

/* Lọc nguồn gợi ý. CHỈ trả về những món CHƯA được thêm, vì món đã thêm thì
   đã nằm ở danh sách đã chọn rồi, hiện lại lần nữa chỉ làm rối. */
function mfgLocGoiY(rows, tuKhoa, gioiHan) {
  var ra = [];
  for (var i = 0; i < (rows || []).length; i++) {
    var r = rows[i];
    if (r.on) continue;
    if (!mfgKhopMon(r, tuKhoa)) continue;
    ra.push(r);
    if (gioiHan && ra.length >= gioiHan) break;
  }
  return ra;
}

/* Vị trí của một mã món trong danh sách, -1 là chưa có. Dùng để KHÔNG BAO
   GIỜ nhân đôi một mã món: tìm thấy món vốn đã nằm trong nhu cầu thì chọn
   chính dòng đó, chứ không báo "Món này đã có trong danh sách" rồi bắt bếp
   tự đi cuộn tìm như tấm tìm cũ. */
function mfgViTriMon(rows, ma) {
  for (var i = 0; i < (rows || []).length; i++) if (rows[i].code === ma) return i;
  return -1;
}

/* Đếm số món THẬT SỰ sẽ được gửi: đã thêm, có công thức, và số lượng dương.
   Nút tạo phải đếm bằng chính phép này, không đếm bằng số dòng đang hiện. */
function mfgDemSeGui(rows) {
  var n = 0;
  for (var i = 0; i < (rows || []).length; i++) {
    var r = rows[i];
    if (r.on && r.bom && r.qty > 0) n++;
  }
  return n;
}

async function scrMfgNew() {
  mfgInitWh();
  /* Mỗi lần mở màn là một PHIÊN. Mọi việc chạy trễ (nhịp chờ ô tìm, hỏi
     Item/BOM/tồn, tìm danh mục) đều nhớ phiên của mình và hỏi conMan()
     trước khi đụng vào màn. Codex tái hiện trên #215 vòng 2: gõ ô tìm rồi
     rời màn trong 260ms, nhịp chờ vẫn vẽ lại màn lệnh sản xuất đè lên màn
     vừa mở. seq chỉ chặn kết quả tìm, không chặn cái draw đó. */
  mfgN.phien = (mfgN.phien || 0) + 1;
  var phien = mfgN.phien;
  clearTimeout(mfgN.tmr);
  var thanMan = null;

  /* PHIÊN PHẢI CÓ HIỆU LỰC NGAY TỪ LÚC ĐANG TẢI.
     -------------------------------------------------------------------
     Bản vòng 3 hỏi `document.getElementById('mfgQ')`, mà ô tìm chỉ ra đời
     SAU khi nhu cầu tải xong. Trong cả cửa sổ đang tải thì conMan() luôn
     trả false, nên không đường nào tự hỏi được "màn còn của mình không",
     và mọi việc chạy trễ trong cửa sổ đó đều lọt. Codex tái hiện đúng hai
     đường trên b31e0b1: tải nhu cầu ban đầu, và quét mã ra món đã có.

     Nay khối chờ mang id `mfgTai`, nên câu hỏi "màn còn đó không" trả lời
     được ở CẢ HAI lúc: đang tải thì mốc là khối chờ, vẽ xong thì mốc là ô
     tìm. Rời sang màn khác là cả hai biến mất. */
  function conMan() {
    if (phien !== mfgN.phien) return false;
    if (!document.getElementById('mfgQ') && !document.getElementById('mfgTai')) return false;
    if (thanMan && thanMan.isConnected === false) return false;
    return true;
  }
  if (!mfgN.rows) {
    frame('Tạo lệnh sản xuất', '<div class="emp" id="mfgTai"><div class="e1">⏳</div></div>');
    var duLieu = null, loiTai = null;
    try { duLieu = await mfgDemand(mfgN.horizon); }
    catch (e) { loiTai = e; }
    /* Kiểm TRƯỚC khi ghi vào mfgN.rows. Mảng đó dùng chung giữa các phiên,
       nên ghi rồi mới kiểm là phiên cũ đã kịp đè dữ liệu của phiên mới. */
    if (!conMan()) return;
    if (loiTai) { mfgN.rows = []; toast(errMsg(loiTai), 5000); }
    else mfgN.rows = duLieu;
  }
  var rows = mfgN.rows;

  function theMon(r, i, laGoiY) {
    var img = r.image ? '<img class="im3" src="' + h(r.image) + '">' : '<div class="im3 im3p">🍰</div>';
    return '<div class="ic1' + (!laGoiY && r.bom ? ' ok' : '') + '" data-i="' + i + '">' +
      '<div class="ih">' + img +
      '<div class="in">' + h(r.name) + '<div class="ig">Mã: ' + h(r.code) +
      (r.bom ? '' : ' &middot; <span class="mno">Chưa có công thức</span>') + '</div></div>' +
      (laGoiY
        ? '<div class="rok rk44" data-them="' + h(r.code) + '">+</div>'
        : '<div class="rok rk44" data-bo="' + h(r.code) + '">&times;</div>') + '</div>' +
      '<div class="stk">' +
      '<div><div class="s1">Phòng ban cần</div><div class="s2">' + num(r.need) + ' ' + h(r.uom) + '</div></div>' +
      '<div><div class="s1">Đã có lệnh</div><div class="s2">' + num(r.wo) + '</div></div>' +
      '<div><div class="s1">Tồn thành phẩm</div><div class="s2">' + num(r.ton) + '</div></div></div>' +
      '<div class="ig" style="padding:8px 12px">Kho nguyên liệu: ' + h(shortWh(mfgNguonCua(r)) || 'Chưa chọn') + '</div>' +
      (laGoiY ? '' :
        (r.bom ?
          '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng sẽ làm</div>' +
          '<div class="qr"><div class="stp"><button data-m="' + i + '">&minus;</button>' +
          '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + r.qty + '">' +
          '<button data-p="' + i + '">+</button></div><div class="uml">' + h(r.uom) + '</div></div></div></div>'
          : '<div class="qw"><button class="btn gh" data-dec="' + i + '">🧾 Khai nguyên liệu đã dùng</button></div>')) +
      '</div>';
  }

  /* MỘT nguồn cho nút tạo: chữ và trạng thái khoá đều tính từ mfgDemSeGui.
     Vẽ màn, gõ số lượng, bấm cộng trừ đều gọi hàm này, không nơi nào tự
     tính lại (điều 18). */
  function veNut() {
    var nut = document.getElementById('mGo');
    if (!nut) return;
    var nsel = mfgDemSeGui(rows);
    nut.textContent = 'Tạo ' + (nsel || '') + ' lệnh sản xuất';
    if (nsel) nut.removeAttribute('disabled'); else nut.setAttribute('disabled', '');
  }

  function draw() {
    var chips = [[0, 'Đến hôm nay'], [1, 'Đến ngày mai'], [7, 'Đến hết tuần']].map(function (c) {
      return '<div class="chip' + (mfgN.horizon === c[0] ? ' on' : '') + '" data-hz="' + c[0] + '">' + c[1] + '</div>';
    }).join('');

    /* ĐÃ THÊM: chỉ những món bếp thật sự đã chọn. Màn chính không trải hết
       danh sách nhu cầu nữa (#206). */
    var daThem = [];
    rows.forEach(function (r, i) { if (r.on) daThem.push({ r: r, i: i }); });

    /* GỢI Ý: nhu cầu sản xuất còn lại, lọc theo từ khoá. Chưa gõ gì thì vẫn
       cho xem vài món đầu để bếp biết ở đây có gì, không bắt gõ mới thấy. */
    var goiY = mfgLocGoiY(rows, mfgN.q, mfgN.q ? 40 : 8);
    var conNhuCau = mfgLocGoiY(rows, '', 0).length;

    var khoiChon = daThem.length
      ? '<div class="sec">Đã chọn ' + daThem.length + ' món</div>' +
        daThem.map(function (x) { return theMon(x.r, x.i, 0); }).join('')
      : '<div class="emp"><div class="e1">🔎</div><div class="e2">Chưa chọn món nào. ' +
        'Gõ tên hoặc mã món vào ô tìm ở trên để thêm.</div></div>';

    var khoiGoiY = '';
    if (mfgN.q && mfgN.q.length >= 2) {
      khoiGoiY = '<div class="sec">Kết quả tìm trong phiếu yêu cầu</div>' +
        (goiY.length
          ? goiY.map(function (r) { return theMon(r, mfgViTriMon(rows, r.code), 1); }).join('')
          : '<div class="emp" style="padding:18px"><div class="e2">Không có món nào đang cần khớp từ khoá này</div></div>') +
        '<div id="mNgoai"></div>';
    } else if (goiY.length) {
      khoiGoiY = '<div class="sec">Đang cần làm' + (conNhuCau > goiY.length ? ' (' + conNhuCau + ' món, gõ để tìm)' : '') + '</div>' +
        goiY.map(function (r) { return theMon(r, mfgViTriMon(rows, r.code), 1); }).join('');
    }

    /* Giữ đường "một chạm chọn hết" mà anh Việt chốt 21/08/2026. Màn không
       trải hết danh sách ra nữa (#206), nhưng nhu cầu vẫn còn, nên chip này
       vẫn là đường nhanh cho bếp muốn làm hết lượt. Khác bản cũ ở chỗ nó nói
       rõ CÓ BAO NHIÊU MÓN, và vẫn không tự tick sẵn món nào. */
    var coBom = rows.filter(function (r) { return r.bom; });
    var chonHet = coBom.length && coBom.every(function (r) { return r.on; });
    var chipChon = coBom.length
      ? '<div class="chip" data-all="1">' +
        (chonHet ? '✕ Bỏ chọn hết' : '✓ Chọn tất cả ' + coBom.length + ' món đang cần') + '</div>'
      : '';

    var body = mfgWhCard(true) + locGonThe([{ ten: 'Hạn cần', ngay: 1, html: '<div class="chips">' + chips + '</div>' }], { nut: chipChon }) +
      '<div style="padding:2px 0 8px;display:flex;gap:8px;align-items:center">' +
      '<input class="nt" id="mfgQ" placeholder="Tìm tên hoặc mã món" ' +
      'style="height:46px;padding:0 12px;flex:1;min-width:0" value="' + h(mfgN.q || '') + '">' +
      '<button class="sbtn" id="mfgScan" title="Quét mã vạch" style="width:46px;height:46px;flex:0 0 46px">&#128247;</button></div>' +
      khoiChon + khoiGoiY +
      '<button class="btn gh" id="mAdd" style="margin-top:4px">+ Thêm món ngoài phiếu yêu cầu</button>';

    var b = frame('Tạo lệnh sản xuất', body, {
      footer: '<button class="btn" id="mGo">Tạo lệnh sản xuất</button>'
    });
    thanMan = b;
    veNut();
    b.addEventListener('input', function (e) {
      var t = e.target;
      if (t.dataset.q != null) {
        rows[+t.dataset.q].qty = parseFloat(t.value) || 0;
        /* Số lượng đổi thì nút tạo phải đổi theo ngay, không chờ vẽ lại.
           Codex bắt trên #215: gõ 0 mà nút vẫn "Tạo 1 lệnh", gõ lại số
           dương sau một lần vẽ lại ở 0 thì nút vẫn khoá. */
        veNut();
      }
      /* Gõ ô tìm thì CHỈ vẽ lại, KHÔNG dựng lại danh sách đã chọn và không
         dựng lại số lượng đã nhập: hai thứ đó nằm trong `rows`, ô tìm chỉ
         lọc phần gợi ý. */
      if (t.id === 'mfgQ') {
        mfgN.q = t.value;
        /* Vô hiệu ngay lượt tìm đang bay, không chờ tới lúc lượt mới phát.
           Codex bắt trên #215: phản hồi của từ khoá cũ về trong 260ms chờ
           của từ khoá mới thì vẫn được vẽ lên màn. */
        mfgN.seq++;
        clearTimeout(mfgN.tmr);
        mfgN.tmr = setTimeout(function () {
          /* Đã rời màn, hoặc màn đã mở lại thành phiên khác: im. */
          if (!conMan()) return;
          draw(); mfgTimNgoai();
        }, 260);
      }
    });
    b.onclick = function (e) {
      if (e.target.closest('[data-kho-theo-mon]')) { mfg.nguon_tay = 0; mfgSaveWh(); return draw(); }
      if (mfgWhTap(e, draw)) return;
      var hz = e.target.closest('[data-hz]');
      if (hz) { mfgN.horizon = +hz.dataset.hz; mfgN.rows = null; return scrMfgNew(); }
      var ca = e.target.closest('[data-all]');
      if (ca) {
        var dangHet = rows.filter(function (r) { return r.bom; }).every(function (r) { return r.on; });
        rows.forEach(function (r) {
          if (!r.bom) return;
          r.on = dangHet ? 0 : 1;
          if (r.on && !(r.qty > 0)) r.qty = 1;
        });
        return draw();
      }
      var th = e.target.closest('[data-them]');
      if (th) {
        var vt = mfgViTriMon(rows, th.dataset.them);
        /* Món vốn đã nằm trong nhu cầu thì CHỌN CHÍNH DÒNG ĐÓ. Trước đây
           tấm tìm cũ báo "Món này đã có trong danh sách" rồi bắt bếp tự đi
           tìm, Codex nêu đúng chỗ này trên #206. */
        if (vt >= 0) { rows[vt].on = 1; if (!(rows[vt].qty > 0)) rows[vt].qty = 1; }
        return draw();
      }
      var bo = e.target.closest('[data-bo]');
      if (bo) {
        var vb = mfgViTriMon(rows, bo.dataset.bo);
        if (vb >= 0) {
          /* Món từ nhu cầu thì chỉ bỏ chọn, vẫn còn trong nguồn gợi ý. Món
             thêm tay thì không còn chỗ nào giữ nó nên xoá hẳn khỏi mảng. */
          if (rows[vb].ngoai) rows.splice(vb, 1);
          else rows[vb].on = 0;
        }
        return draw();
      }
      var t = e.target.closest('[data-m],[data-p],[data-dec]');
      if (!t) return;
      if (t.dataset.m != null) { var j = +t.dataset.m; rows[j].qty = Math.max(0, r3(rows[j].qty - 1)); var el = b.querySelector('[data-q="' + j + '"]'); if (el) el.value = rows[j].qty; return veNut(); }
      if (t.dataset.p != null) { var k2 = +t.dataset.p; rows[k2].qty = r3(rows[k2].qty + 1); var e2 = b.querySelector('[data-q="' + k2 + '"]'); if (e2) e2.value = rows[k2].qty; return veNut(); }
      if (t.dataset.dec != null) {
        var r = rows[+t.dataset.dec];
        busy(1);
        mfgLoadItem(r.code).then(function (it) {
          /* Cùng họ với hai đường trên: chờ xong rồi mới nhảy màn. Người ta
             đã đi chỗ khác mà vẫn nhảy sang màn Khai nguyên liệu là giật
             mất màn đang xem. */
          if (!conMan()) return;
          mfgD = { code: r.code, name: r.name, stock_uom: it.stock_uom, meta: it, qty: r.qty || 1, mats: [], saveBom: 1 };
          go(scrMfgDeclare);
        }).catch(function (err) { toast(errMsg(err)); }).then(function () { busy(0); });
      }
    };

    document.getElementById('mAdd').onclick = function () {
      mfgPickItem('Thêm món cần làm', leavesUnder(['Bán ra', 'Sản xuất']), function (code) {
        return mfgThemNgoai(code);
      });
    };
    /* Quét mã vạch ngay cạnh ô tìm (AGENTS.md mục 5: có mã thì có nút quét).
       Dùng lại đúng đường quét của các màn khác. Món quét ra mà đang nằm
       trong nhu cầu thì chọn chính dòng đó, không thì thêm như món ngoài. */
    document.getElementById('mfgScan').onclick = async function () {
      var code = await scanBarcode();
      /* Hỏi lại sau MỖI lần chờ: quét xong rồi tra mã là hai nhịp chờ, đủ
         để người ta thoát ra và mở lại màn khác. */
      if (!code || !conMan()) return;
      busy(1);
      /* Không nuốt lỗi tra cứu (Codex trên #220). Mất mạng, hết quyền hay
         máy chủ lỗi thì phải nói đúng chuyện đó và bảo quét lại; câu "Không
         tìm thấy" chỉ dành cho lúc đã hỏi được máy chủ mà không có món. Nói
         lẫn hai chuyện là nhân viên đi tìm một mã không hề thiếu. */
      var kq = { ma: null, loi: null };
      try { kq = await traHangTheoMaVach(code); } catch (e) { kq = { ma: null, loi: e }; }
      busy(0);
      if (!conMan()) return;
      if (kq.loi) return toast('Chưa tra được mã vạch ' + code + ': ' + errMsg(kq.loi) + '. Kiểm tra mạng rồi quét lại.', 6000);
      if (!kq.ma) return toast('Không tìm thấy hàng hoá có mã vạch này');
      return mfgThemNgoai(kq.ma);
    };
    document.getElementById('mGo').onclick = async function () {
      /* Chặn bấm lặp. Bếp bấm hai lần vì lần đầu tưởng chưa ăn thì trước đây
         ra hai bộ lệnh giống hệt nhau. */
      if (mfgN.dangGui) return;
      var sel = rows.filter(function (r) { return r.on && r.bom && r.qty > 0; });
      if (!sel.length) return toast('Chưa chọn món nào');
      if (!mfg.src || !mfg.fg) return toast('Chưa chọn kho nguyên liệu hoặc kho thành phẩm');
      mfgN.dangGui = 1;
      busy(1);
      var made = [], errs = [];
      for (var i = 0; i < sel.length; i++) {
        try { made.push(await mfgCreateWO(sel[i])); }
        catch (err) { errs.push(sel[i].name + ': ' + errMsg(err)); }
      }
      busy(0);
      mfgN.dangGui = 0;
      if (errs.length) toast(errs[0], 6000);
      if (!made.length) return;
      toast('Đã tạo ' + made.length + ' lệnh sản xuất');
      mfgN.rows = null;
      mfgN.q = '';
      go(function () { return scrMfgBtp(made, 1); }, true);
    };
  }

  /* Thêm một món KHÔNG nằm trong nhu cầu: hỏi máy chủ đơn vị, công thức và
     tồn, rồi cắm vào danh sách đã chọn. Không bao giờ nhân đôi mã món. */
  async function mfgThemNgoai(code) {
    /* Chặn ngay CỬA VÀO, không chỉ ở cuối đường tải món. Đường quét mã đã
       chờ hai lần trước khi tới đây, nên tới nơi thì màn có thể đã là của
       phiên khác; nhánh "món đã có" bên dưới ghi thẳng vào mảng dùng chung
       rồi vẽ, tức là món của phiên cũ tự mọc ra ở màn phiên mới. */
    if (!conMan()) return;
    var vt = mfgViTriMon(rows, code);
    if (vt >= 0) { rows[vt].on = 1; if (!(rows[vt].qty > 0)) rows[vt].qty = 1; return draw(); }
    /* Khoá theo mã trong lúc còn đang hỏi máy chủ. Codex tái hiện trên
       #215: bấm kép một món ngoài khi Item/BOM/tồn chưa về thì mảng có hai
       dòng cùng mã và gửi hai lệnh. Lớp busy() không được coi là hàng rào
       cho bất biến "mỗi mã một dòng". */
    if (mfgN.dangThem[code]) return mfgN.dangThem[code];
    busy(1);
    var viec = (async function () {
      try {
        var it = await mfgLoadItem(code);
        var bm = await bomOf([code]);
        var tn = await stockOf([code], mfg.fg);
        /* Rời màn trong lúc chờ thì bỏ hẳn, không cắm vào mảng: mảng có thể
           đang được phiên mới dùng chung, cắm vào là món tự mọc ra ở màn
           người ta vừa mở. */
        if (!conMan()) return;
        /* Kiểm lại SAU khi chờ: trong lúc chờ có thể một đường khác (quét
           mã, chọn từ nhu cầu) đã đưa đúng mã này vào rồi. */
        var vt2 = mfgViTriMon(rows, code);
        if (vt2 >= 0) { rows[vt2].on = 1; if (!(rows[vt2].qty > 0)) rows[vt2].qty = 1; }
        else rows.push({
          code: code, name: it.item_name || code, uom: it.stock_uom, image: it.image || '',
          need: 0, wo: 0, ton: tn[code] || 0, bom: bm[code] ? bm[code].name : '',
          qty: 1, on: 1, ngoai: 1, kho_mac_dinh: it.custom_kho_nguyen_lieu_sx || ''
        });
        draw();
      } catch (err) { toast(errMsg(err)); } finally { busy(0); delete mfgN.dangThem[code]; }
    })();
    mfgN.dangThem[code] = viec;
    return viec;
  }

  /* Tìm tiếp trên danh mục hàng hoá song song với phần nhu cầu. Kết quả về
     NGƯỢC THỨ TỰ thì bỏ, chỉ nhận lần gọi mới nhất và đúng từ khoá đang trên
     màn: bếp gõ nhanh thì phản hồi cũ về sau sẽ đè lên phản hồi mới. */
  async function mfgTimNgoai() {
    var q = String(mfgN.q || '').trim();
    var oNgoai = document.getElementById('mNgoai');
    if (!oNgoai) return;
    if (q.length < 2) { oNgoai.innerHTML = ''; return; }
    var my = ++mfgN.seq;
    var res = [], loi = '';
    try {
      /* v583: tim theo tung tu, bo dau, bo dau cau o may chu (timList). */
      res = await timList('Item', q, ['name', 'item_name'], {
        fields: ['name', 'item_name', 'stock_uom', 'image'],
        filters: { disabled: 0, has_variants: 0, item_group: ['in', leavesUnder(['Bán ra', 'Sản xuất'])] },
        limit_page_length: 20, order_by: 'item_name'
      });
    } catch (e) { loi = errMsg(e); }
    /* Chỉ nhận khi vẫn là lượt mới nhất VÀ từ khoá trên màn vẫn là từ khoá
       đã hỏi. Hai điều kiện, vì seq đã tăng ngay lúc gõ (xem ô tìm). */
    if (my !== mfgN.seq || String(mfgN.q || '').trim() !== q) return;
    if (!conMan()) return;
    var o2 = document.getElementById('mNgoai');
    if (!o2) return;
    if (loi) {
      /* Lỗi mạng hay quyền KHÔNG được hiện như "không tìm thấy" (AGENTS.md
         mục 7). Danh sách đã chọn vẫn giữ nguyên, chỉ vùng này đổi. */
      o2.innerHTML = '<div class="emp" style="padding:18px"><div class="e2">Không tìm được trong danh mục hàng hoá: ' +
        h(loi) + '</div><button class="btn gh" id="mNgoaiLai" style="margin-top:10px">Thử tìm lại</button></div>';
      var nl = document.getElementById('mNgoaiLai');
      if (nl) nl.onclick = function () { mfgTimNgoai(); };
      return;
    }
    var ds = res.filter(function (it) { return mfgViTriMon(rows, it.name) < 0; });
    if (!ds.length) { o2.innerHTML = ''; return; }
    o2.innerHTML = '<div class="sec">Món khác trong danh mục</div>' + ds.map(function (it) {
      return '<div class="li" data-ngoai="' + h(it.name) + '">' +
        (it.image ? '<img class="im" src="' + h(it.image) + '" loading="lazy">' : '<div class="im imp">🍰</div>') +
        '<div class="lt"><div class="l1">' + h(it.item_name || it.name) + '</div>' +
        '<div class="l2">Mã: ' + h(it.name) + ' &middot; ' + h(it.stock_uom || '') + '</div></div></div>';
    }).join('');
    o2.onclick = function (e) {
      var r = e.target.closest('[data-ngoai]');
      if (r) mfgThemNgoai(r.dataset.ngoai);
    };
  }

  draw();
  mfgTimNgoai();
}

/* gop nhu cau tu cac phieu yeu cau san xuat da duyet */
async function mfgDemand(horizon) {
  var td = today();
  var to = addDays(td, horizon || 0);
  var from = addDays(td, -45);
  var docs = await getList('Material Request', {
    fields: ['name', 'trang_thai_bep'],
    filters: [['material_request_type', '=', 'Manufacture'], ['docstatus', '=', 1],
    ['schedule_date', '>=', from], ['schedule_date', '<=', to]],
    limit_page_length: 0
  });
  var names = docs.filter(function (d) { return d.trang_thai_bep !== 'Đã xong'; }).map(function (d) { return d.name; });
  var lines = [];
  if (names.length) {
    lines = await inChunks(names, 60, function (lot) {
      return getList('Material Request Item', {
        parent: 'Material Request',
        fields: ['item_code', 'item_name', 'qty', 'stock_qty', 'uom', 'stock_uom', 'bep_da_lam'],
        filters: { parent: ['in', lot] }, limit_page_length: 0
      });
    });
  }
  var agg = {}, order = [];
  lines.forEach(function (l) {
    if (l.bep_da_lam) return;
    var c = l.item_code;
    if (!agg[c]) { agg[c] = { code: c, name: l.item_name || c, uom: l.stock_uom || l.uom, need: 0, wo: 0, ton: 0 }; order.push(c); }
    agg[c].need += (l.stock_qty || l.qty || 0);
  });
  if (!order.length) return [];
  var wq = await openWoQty(order);
  var tn = await stockOf(order, mfg.fg);
  var bm = await bomOf(order);
  var meta = {};
  var mrows = await inChunks(order, 80, function (lot) {
    return getList('Item', { fields: ['name', 'item_name', 'image', 'stock_uom', 'custom_kho_nguyen_lieu_sx'], filters: { name: ['in', lot] }, limit_page_length: 0 });
  });
  mrows.forEach(function (m) { meta[m.name] = m; });
  return order.map(function (c) {
    var a = agg[c], m = meta[c] || {};
    a.wo = wq[c] || 0;
    a.ton = tn[c] || 0;
    a.image = m.image || '';
    a.kho_mac_dinh = m.custom_kho_nguyen_lieu_sx || '';
    a.name = m.item_name || a.name;
    a.uom = m.stock_uom || a.uom;
    a.bom = bm[c] ? bm[c].name : '';
    a.qty = Math.max(0, r3(a.need - a.wo));
    /* KHONG tu tick san mon nao (anh Viet 21/08/2026). Truoc day mon nao
       con thieu la may tick het, bep quen nhin la mot cham "Tao 38 lenh"
       de ra 38 lenh that. Gio bep tu tick tung mon, hoac cham "Chon tat
       ca" khi that su muon het. */
    a.on = 0;
    return a;
  }).filter(function (a) { return a.need > 0; });
}

/* Nổ nhiều cấp: LUÔN LÀ 1 kể từ 03/09/2026.

   Từ 21/08 tới 03/09 chỗ này hỏi hệ qua phantom.trang_thai, và hàm đó trả
   0 hễ CÒN MỘT mã bán thành phẩm chưa chuyển phantom. Ngày 03/09 đo trên
   site: đúng một mã BTPB00024 còn theo tồn, thế là toàn bộ lệnh từ app nổ
   một cấp. Nổ một cấp thì ERPNext lọc IM LẶNG mọi dòng bán thành phẩm
   phantom khỏi bảng nguyên liệu, hoàn tất vẫn báo thành công mà bột trứng
   bên trong không bị trừ. Một công tắc "tất cả hoặc không" cho cả tiệm là
   quá mong manh.

   Phantom là luật đã chốt (21/08 và 25/08), và từ v402 các công thức BTP
   mang cờ phantom chính thức của ERPNext nên nổ đúng ở cả hai chế độ. Ghi
   cứng 1. Mã nào lỡ còn theo tồn thì phantom.trang_thai vẫn liệt kê để
   quản lý đi gỡ, nhưng không được kéo cả tiệm về nổ một cấp nữa. */
var mfgPhantom = 1;

async function mfgNoNhieuCap() {
  return 1;
}

async function mfgCreateWO(row) {
  var doc = {
    doctype: 'Work Order', company: COMPANY,
    production_item: row.code, item_name: row.name, bom_no: row.bom,
    qty: row.qty, stock_uom: row.uom,
    fg_warehouse: row.fg || mfg.fg, source_warehouse: mfgNguonCua(row),
    skip_transfer: 1, use_multi_level_bom: await mfgNoNhieuCap(),
    planned_start_date: today() + ' 05:00:00'
  };
  var ins = await api('frappe.client.insert', { doc: doc });
  var sub = await api('frappe.client.submit', { doc: ins });
  return (sub && sub.name) || ins.name;
}

/* ---------- 12c-3. May de xuat lenh ban thanh pham, bep bam duyet ---------- */
async function scrMfgBtp(woNames, depth) {
  depth = depth || 1;
  frame('Bán thành phẩm cần làm', '<div class="emp"><div class="e1">⏳</div></div>');
  var rows = [];
  try {
    var wis = await inChunks(woNames, 50, function (lot) {
      return getList('Work Order Item', {
        parent: 'Work Order', fields: ['item_code', 'item_name', 'required_qty', 'stock_uom'],
        filters: { parent: ['in', lot] }, limit_page_length: 0
      });
    });
    var agg = {}, order = [];
    wis.forEach(function (w) {
      var c = w.item_code;
      if (!agg[c]) { agg[c] = { code: c, name: w.item_name || c, uom: w.stock_uom, need: 0 }; order.push(c); }
      agg[c].need += (w.required_qty || 0);
    });
    var bm = await bomOf(order);
    var fr = await freshOf(order);
    /* v648: mon may tu lam (lam tuoi, cap 1, cap 2) KHONG hien o day: bep chi
       bam Hoan tat mon chinh, may lam phan thieu luc do. Lam san tu truoc thi
       tao lenh rieng o man Tao lenh san xuat nhu mon ngoai phieu yeu cau. */
    var tuLam = order.filter(function (c) { return !!bm[c] && !!fr[c]; }).length;
    var prod = order.filter(function (c) { return !!bm[c] && !fr[c]; });
    if (prod.length) {
      var tn = await stockOf(prod, mfg.src);
      var wq = await openWoQty(prod);
      rows = prod.map(function (c) {
        var a = agg[c];
        a.ton = tn[c] || 0; a.wo = wq[c] || 0; a.bom = bm[c].name;
        a.short = r3(a.need - a.ton - a.wo);
        a.qty = a.short > 0 ? Math.ceil(a.short) : 0;
        a.on = a.short > 0 ? 1 : 0;
        /* Ban thanh pham nhap ve KHO NGUYEN LIEU cua bep, khong phai kho
           thanh pham (luat 28/08/2026). Truoc 03/09 dong nay khong co fg
           nen mfgCreateWO lay mfg.fg = kho Thanh pham: lenh banh cha rut
           ruot banh o kho Nguyen lieu bao thieu, stockOf doc ton o do bang
           0, may lai de xuat lam ruot banh lan nua, ra lenh trung. */
        a.fg = mfg.src; a.src = mfg.src;
        return a;
      }).filter(function (a) { return a.short > 0; });
    }
  } catch (e) { toast(errMsg(e), 5000); }

  if (!rows.length) {
    toast(tuLam ? 'Ruột bánh, bánh khuôn còn thiếu máy sẽ tự làm khi bấm Hoàn tất món chính' : 'Không cần làm thêm bán thành phẩm nào', 5000);
    return go(scrMfgList, true);
  }

  function draw() {
    var nsel = rows.filter(function (r) { return r.on; }).length;
    var body = '<div class="rcvh">Máy tính ra các bán thành phẩm còn thiếu để làm được số bánh vừa tạo lệnh. ' +
      'Bếp xem lại rồi bấm duyệt, máy sẽ tạo lệnh sản xuất cho từng loại. ' +
      'Các loại làm tươi như mousse hay bán thành phẩm cấp 2 không hiện ở đây, máy sẽ tự làm khi bếp bấm hoàn tất lệnh của món cha.</div>' +
      rows.map(function (r, i) {
        return '<div class="ic1' + (r.on ? ' ok' : '') + '">' +
          '<div class="ih"><div class="n">' + (i + 1) + '</div>' +
          '<div class="in">' + h(r.name) + '<div class="ig">Mã: ' + h(r.code) + '</div></div>' +
          '<div class="rok" data-k="' + i + '">&#10003;</div></div>' +
          '<div class="stk">' +
          '<div><div class="s1">Công thức cần</div><div class="s2">' + num(r.need) + ' ' + h(r.uom) + '</div></div>' +
          '<div><div class="s1">Tồn kho NVL</div><div class="s2">' + num(r.ton) + '</div></div>' +
          '<div><div class="s1">Còn thiếu</div><div class="s2" style="color:#c93a3a">' + num(r.short) + '</div></div></div>' +
          '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng sẽ làm</div>' +
          '<div class="qr"><div class="stp"><button data-m="' + i + '">&minus;</button>' +
          '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + r.qty + '">' +
          '<button data-p="' + i + '">+</button></div><div class="uml">' + h(r.uom) + '</div></div></div></div>' +
          '</div>';
      }).join('') +
      '<button class="btn gh" id="mSkip" style="margin-top:4px">Bỏ qua bước này</button>';

    var b = frame('Bán thành phẩm cần làm', body, {
      footer: '<button class="btn" id="mBtpGo"' + (nsel ? '' : ' disabled') + '>Duyệt và tạo ' + (nsel || '') + ' lệnh</button>'
    });
    b.addEventListener('input', function (e) {
      if (e.target.dataset.q != null) rows[+e.target.dataset.q].qty = parseFloat(e.target.value) || 0;
    });
    b.onclick = function (e) {
      var t = e.target.closest('[data-k],[data-m],[data-p]'); if (!t) return;
      if (t.dataset.k != null) { var i = +t.dataset.k; rows[i].on = !rows[i].on; return draw(); }
      if (t.dataset.m != null) { var j = +t.dataset.m; rows[j].qty = Math.max(0, r3(rows[j].qty - 1)); var el = b.querySelector('[data-q="' + j + '"]'); if (el) el.value = rows[j].qty; return; }
      if (t.dataset.p != null) { var k2 = +t.dataset.p; rows[k2].qty = r3(rows[k2].qty + 1); var e2 = b.querySelector('[data-q="' + k2 + '"]'); if (e2) e2.value = rows[k2].qty; }
    };
    document.getElementById('mSkip').onclick = function () { go(scrMfgList, true); };
    document.getElementById('mBtpGo').onclick = async function () {
      var sel = rows.filter(function (r) { return r.on && r.qty > 0; });
      if (!sel.length) return toast('Chưa chọn món nào');
      busy(1);
      var made = [], errs = [];
      for (var i = 0; i < sel.length; i++) {
        try { made.push(await mfgCreateWO(sel[i])); }
        catch (err) { errs.push(sel[i].name + ': ' + errMsg(err)); }
      }
      busy(0);
      if (errs.length) toast(errs[0], 6000);
      if (!made.length) return;
      toast('Đã tạo ' + made.length + ' lệnh bán thành phẩm');
      if (depth < 4) return go(function () { return scrMfgBtp(made, depth + 1); }, true);
      go(scrMfgList, true);
    };
  }
  draw();
}

/* ---------- 12c-4. Chi tiet lenh va hoan tat san xuat ---------- */
/* Hop hoan tat: hai o so - "lam theo lenh" de tru nguyen lieu, va "thuc te
   can duoc" de nhap kho thanh pham (anh Viet 21/08/2026). Trai dua nay ra
   900 gram cui, trai mai 1.100; khoa cung so ly thuyet la ep bep khai man
   cho khop, va so lieu chet tu do. Tran vuot lenh dat o may chu (50%%),
   vuot nua thi may chu tu chan voi cau ro rang. */
/* O nhap so luc hoan tat, co CHO CHON DON VI TINH.

   Anh Viet 30/08/2026: "voi BTP thi se la can so luong lam duoc la bao
   nhieu theo don vi tinh la gram chang han, nen can co cho chon don vi
   tinh luc nhap, goi y theo don vi tinh mac dinh cua mon".

   Don vi mac dinh la don vi kho cua mon, tuc dung cai ma so lieu trong he
   dang tinh theo. Doi sang kg thi may quy doi lai CA HAI o ngay tai cho,
   de bep nhin thay 0,7 kg chu khong phai tu chia 700 cho 1000 trong dau.

   Con so tra ve LUON quy ve don vi kho. Tra ve theo don vi bep vua chon
   thi moi noi goi ham nay phai tu nho ma nhan lai, quen mot cho la ghi sai
   kho gap nghin lan. */
/* Nho so bep hay go cho tung mon.

   Anh Viet duyet 31/08/2026: "bep hay lam chan me, may hoc so bep hay go
   cho tung mon roi goi y san".

   May KHONG tu dien so cu de len o nhap. So mac dinh van la "con lai" cua
   lenh, vi do moi la so dung theo phieu yeu cau; so cu chi hien thanh chip
   ben duoi, bam mot cai la vao o. Tu dien de len thi bep go Enter theo
   thoi quen la ghi so sai vao but toan kho, ma but toan kho khong sua lai
   duoc.

   Nho theo DON VI bep da chon, khong quy ve don vi kho: bep nho "2 kg"
   chu khong nho "2000 gram". */
var MFG_NHO = 'vgb_mfg_so';
function mfgDocNho() {
  try { return JSON.parse(localStorage.getItem(MFG_NHO) || '{}') || {}; }
  catch (e) { return {}; }
}
function mfgNhoCua(ma) {
  if (!ma) return null;
  var m = mfgDocNho();
  var o = m[ma];
  return (o && o.ds && o.ds.length) ? o : null;
}
function mfgNhoSo(ma, soKho, dvt, heSo) {
  if (!ma || !(soKho > 0)) return;
  try {
    var m = mfgDocNho();
    var v = { so: r3(soKho / (heSo || 1)), dvt: dvt || '' };
    var ds = ((m[ma] || {}).ds || []).filter(function (x) {
      return !(x.dvt === v.dvt && Math.abs(x.so - v.so) < 0.0001);
    });
    ds.unshift(v);
    m[ma] = { dvt: v.dvt, ds: ds.slice(0, 2) };
    /* Chan localStorage phinh mai: bo mon cu nhat khi qua 150 mon. */
    var k = Object.keys(m);
    while (k.length > 150) { delete m[k.shift()]; }
    localStorage.setItem(MFG_NHO, JSON.stringify(m));
  } catch (e) { }
}

/* O nhap so luc hoan tat, co CHO CHON DON VI TINH.

   Anh Viet 30/08/2026: "voi BTP thi se la can so luong lam duoc la bao
   nhieu theo don vi tinh la gram chang han, nen can co cho chon don vi
   tinh luc nhap, goi y theo don vi tinh mac dinh cua mon".

   Don vi mac dinh la don vi kho cua mon, tuc dung cai ma so lieu trong he
   dang tinh theo; neu bep da tung chon don vi khac cho mon nay thi lay lai
   don vi do. Doi don vi thi may quy doi lai CA HAI o ngay tai cho, de bep
   nhin thay 0,7 kg chu khong phai tu chia 700 cho 1000 trong dau.

   Con so tra ve LUON quy ve don vi kho. Tra ve theo don vi bep vua chon
   thi moi noi goi ham nay phai tu nho ma nhan lai, quen mot cho la ghi sai
   kho gap nghin lan. */
function mfgSheetHoanTat(left, uom, cacDvt, maMon, tieuDe) {
  return new Promise(function (res) {
    var ds = (cacDvt && cacDvt.length) ? cacDvt.slice() : [{ dvt: uom || '', he_so: 1 }];
    if (!ds.filter(function (x) { return x.dvt === uom; }).length) ds.unshift({ dvt: uom || '', he_so: 1 });
    var nho = mfgNhoCua(maMon);
    var hs = 1, dvt = uom || '';
    if (nho && nho.dvt) {
      var u0 = ds.filter(function (x) { return x.dvt === nho.dvt; })[0];
      if (u0) { dvt = u0.dvt; hs = u0.he_so || 1; }
    }
    function q(v) { return r3((v || 0) / hs); }
    var sel = ds.length > 1
      ? '<select class="uom" id="htDvt">' + ds.map(function (u) {
        return '<option value="' + h(u.dvt) + '" data-hs="' + u.he_so + '"' +
          (u.dvt === dvt ? ' selected' : '') + '>' + h(u.dvt) + '</option>';
      }).join('') + '</select>'
      : '<div class="uml">' + h(dvt) + '</div>';
    var goi = (nho && nho.ds.length)
      ? '<div class="goiy">' + nho.ds.map(function (x, i) {
        return '<i data-goi="' + i + '">' + (i ? 'Rồi ' : 'Lần trước ') + h(num(x.so)) + ' ' + h(x.dvt) + '</i>';
      }).join('') + '</div>' : '';
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:4px">' + h(tieuDe || 'Hoàn tất lệnh sản xuất') + '</div>' +
      '<div style="font-size:12.5px;color:#8a8f9c;margin-bottom:12px;line-height:1.5">Nguyên liệu trừ theo số làm; thành phẩm nhập kho theo số CÂN THỰC TẾ. Hai số lệch nhau bao nhiêu, máy ghi lại bấy nhiêu.</div>' +
      '<div style="font-size:12px;color:#8a8f9c;margin-bottom:6px">Số lượng làm theo lệnh (còn lại <span id="htCon">' + num(q(left)) + '</span>)</div>' +
      '<div class="qr" style="margin-bottom:8px"><div class="stp"><button data-m1>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" id="htLenh" value="' + r3(left / hs) + '"><button data-p1>+</button></div>' +
      sel + '</div>' + goi +
      /* v646 Cài đặt tự động hoá, luật ô số anh Việt duyệt 09/11/2026: số
         làm ra là số ĐẾM, để trống cho người nhập. Điền sẵn số lệnh thì bếp
         bấm Hoàn tất cho qua và kho thành phẩm mang số không ai cân. */
      '<div style="font-size:12px;color:#8a8f9c;margin:12px 0 6px">Thực tế cân được (bắt buộc nhập, kể cả bằng số theo lệnh)</div>' +
      '<div class="qr"><div class="stp"><button data-m2>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" id="htCan" value="" placeholder="Nhập số cân"><button data-p2>+</button></div>' +
      '<div class="uml" id="htU2">' + h(dvt) + '</div></div>' +
      '<button class="btn gr" data-y style="margin-top:14px">✅ Hoàn tất</button>' +
      '<button class="btn gh" data-n style="margin-top:9px">Huỷ</button></div>';
    document.body.appendChild(ov);
    var i1 = ov.querySelector('#htLenh'), i2 = ov.querySelector('#htCan');
    function v(x) { return Math.max(0, parseFloat(x.value) || 0); }
    var sl = ov.querySelector('#htDvt');
    if (sl) sl.onchange = function () {
      var o = sl.options[sl.selectedIndex];
      var moi = parseFloat(o.getAttribute('data-hs')) || 1;
      /* Quy doi tai cho: con so dang hien la theo don vi CU, nhan he so cu
         de ve don vi kho roi chia he so moi. */
      i1.value = r3(v(i1) * hs / moi);
      /* v646 Codex 549 (4204048): ô cân còn trống thì để trống. Đổi thành 0 là
         lách được luật bắt buộc nhập, rồi máy chủ lấy số theo lệnh thay cho 0. */
      if (String(i2.value).trim() !== '') i2.value = r3(v(i2) * hs / moi);
      hs = moi; dvt = sl.value;
      ov.querySelector('#htU2').textContent = dvt;
      ov.querySelector('#htCon').textContent = num(r3(left / hs));
    };
    ov.onclick = function (e) {
      var t = e.target;
      var g = t.closest && t.closest('[data-goi]');
      if (g && nho) {
        var x = nho.ds[+g.dataset.goi];
        if (x) {
          if (sl && x.dvt && x.dvt !== dvt) {
            sl.value = x.dvt;
            var o2 = sl.options[sl.selectedIndex];
            hs = parseFloat(o2.getAttribute('data-hs')) || 1;
            dvt = sl.value;
            ov.querySelector('#htU2').textContent = dvt;
            ov.querySelector('#htCon').textContent = num(r3(left / hs));
          }
          i1.value = x.so;
        }
        return;
      }
      /* v646 Codex 549 (43cd129): bấm trừ trên ô còn trống thì để trống. Thành 0 là
         lách luật bắt buộc cân, máy chủ lại lấy số theo lệnh thay cho 0. */
      function bum(inp, d) {
        if (d < 0 && String(inp.value).trim() === '') return;
        inp.value = Math.max(0, r3(v(inp) + d));
      }
      if (t.hasAttribute && t.hasAttribute('data-m1')) return bum(i1, -1);
      if (t.hasAttribute && t.hasAttribute('data-p1')) return bum(i1, 1);
      if (t.hasAttribute && t.hasAttribute('data-m2')) return bum(i2, -1);
      if (t.hasAttribute && t.hasAttribute('data-p2')) return bum(i2, 1);
      if (t.hasAttribute && t.hasAttribute('data-y')) {
        if (String(i2.value).trim() === '') {
          toast('Nhập số cân được thật trước đã', 3500);
          try { i2.focus(); } catch (e3) { }
          return;
        }
        var r = { theo_lenh: r3(v(i1) * hs), thuc_te: r3(v(i2) * hs), dvt: dvt, he_so: hs };
        ov.remove(); return res(r);
      }
      if (t.hasAttribute && t.hasAttribute('data-n') || t === ov) { ov.remove(); return res(null); }
    };
  });
}

/* Hop "May lam luon giup bep" ve lai bang chip (anh Viet 21/08/2026):
   truoc la mot khoi chu gach dau dong kho doc tren dien thoai, gio moi
   nguyen lieu la mot vien chip, thieu ton thi chip do, va nut xac nhan
   ro rang o cuoi. */
function mfgSheetKe(plan, nvl, src) {
  return new Promise(function (res) {
    function chip(t, phu, bad) {
      return '<span style="display:inline-block;margin:0 6px 8px 0;padding:7px 11px;border-radius:99px;' +
        'font-size:12.5px;font-weight:600;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;' +
        (bad ? 'background:#fde8e8;color:#b3261e;border:1px solid #f5c2c0'
             : 'background:#eef2f7;color:#374151;border:1px solid #e2e8f0') + '">' +
        h(t) + (phu ? ' <span style="font-weight:500;opacity:.75">' + h(phu) + '</span>' : '') + '</span>';
    }
    var thieu = (nvl || []).filter(function (x) { return mfgChipNvl(x).bad; });
    var html = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px);max-height:82vh;overflow:auto">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:4px">Máy làm luôn giúp bếp</div>' +
      '<div style="font-size:12.5px;color:#8a8f9c;margin-bottom:12px;line-height:1.5">' +
      'Bán thành phẩm còn thiếu tồn (làm tươi, ruột bánh cấp 1, bánh khuôn cấp 2). Máy tự tạo lệnh, trừ nguyên liệu theo công thức ngay trước khi hoàn tất món chính; phần đã có tồn thì dùng tồn. Bút toán kho ghi xong không sửa lại được.</div>' +
      '<div style="font-size:11.5px;color:#98a2b3;margin-bottom:7px;letter-spacing:.4px">MÁY SẼ LÀM</div><div>' +
      (plan || []).map(function (f) { return chip(f.name, num(f.qty) + ' ' + (f.uom || ''), false); }).join('') + '</div>';
    if ((nvl || []).length) {
      html += '<div style="font-size:11.5px;color:#98a2b3;margin:10px 0 7px;letter-spacing:.4px">NGUYÊN LIỆU SẼ TRỪ · KHO ' +
        h(shortWh(src).toUpperCase()) + '</div><div>' +
        nvl.slice(0, 24).map(function (x) {
          var c = mfgChipNvl(x);
          return chip(x.name, c.phu, c.bad);
        }).join('') +
        (nvl.length > 24 ? chip('và ' + (nvl.length - 24) + ' nguyên liệu nữa', '', false) : '') + '</div>';
      if (thieu.length) {
        html += '<div style="font-size:12.5px;color:#b3261e;margin-top:6px;line-height:1.5">Có ' + thieu.length +
          ' nguyên liệu kho bếp không đủ. Máy tự lấy mã thay thế đã duyệt nếu còn; hết cả thì dừng, không ghi âm kho, và cho bếp gửi phiếu xin kho tổng.</div>';
      }
    }
    html += '<button class="btn gr" data-y style="margin-top:14px">✅ Xác nhận tạo lệnh</button>' +
      '<button class="btn gh" data-n style="margin-top:9px">Huỷ</button></div>';
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = html;
    document.body.appendChild(ov);
    ov.onclick = function (e) {
      var t = e.target;
      if (t.hasAttribute && t.hasAttribute('data-y')) { ov.remove(); return res(true); }
      if ((t.hasAttribute && t.hasAttribute('data-n')) || t === ov) { ov.remove(); return res(false); }
    };
  });
}

async function scrMfgView(name) {
  frame('Lệnh sản xuất', '<div class="emp"><div class="e1">⏳</div></div>');
  var d = null;
  try { d = await mfgDocLenh(name); }
  catch (e) { toast(errMsg(e), 5000); return; }
  var mats = d.required_items || [];
  var src = d.source_warehouse || '';
  var quaWip = !d.skip_transfer || d.from_wip_warehouse;
  function khoDong(m) { return quaWip ? d.wip_warehouse : (m.source_warehouse || src); }
  var tn = {}, nhomKho = {}, loiKho = {};
  mats.forEach(function (m) { var k = khoDong(m) || ''; (nhomKho[k] || (nhomKho[k] = [])).push(m.item_code); });
  await Promise.all(Object.keys(nhomKho).map(async function (k) {
    if (!k) { loiKho[k] = true; return; }
    try { tn[k] = await stockOf(nhomKho[k], k); }
    catch (e) { loiKho[k] = true; }
  }));
  var left = mfgConLai(d);
  var canDo = d.docstatus === 1 && WODONE.indexOf(d.status) < 0 && left > 0;

  var anh = '';
  try { var it0 = await mfgLoadItem(d.production_item); anh = it0.image || ''; } catch (e) { }
  var head = '<div class="card"><div class="kpg" style="display:flex;gap:10px;align-items:flex-start">' +
    anhMon(anh) + '<div style="flex:1;min-width:0">' +
    '<div style="font-size:18px;font-weight:700;line-height:1.3">' + h(d.item_name || d.production_item) + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;margin-top:5px">' + h(d.name) + ' &middot; ' + h(WOST[d.status] || d.status) + '</div>' +
    '</div></div><div class="stk">' +
    '<div><div class="s1">Cần làm</div><div class="s2">' + kl(d.qty, d.stock_uom) + '</div></div>' +
    '<div><div class="s1">Đã làm</div><div class="s2">' + kl(d.produced_qty || 0, d.stock_uom) + '</div></div>' +
    '<div><div class="s1">Còn lại</div><div class="s2">' + kl(left, d.stock_uom) + '</div></div></div>' +
    '<div class="fld"><div class="fi">🧂</div><div class="ft"><div class="fl">Trừ nguyên liệu tại kho</div>' +
    '<div class="fv">' + h(shortWh(quaWip ? d.wip_warehouse : src) || 'Chưa có') + (quaWip ? ' (kho dở dang)' : ' (xem từng dòng bên dưới)') + '</div></div></div>' +
    '<div class="fld"><div class="fi">🎂</div><div class="ft"><div class="fl">Nhập thành phẩm vào kho</div>' +
    '<div class="fv">' + h(shortWh(d.fg_warehouse) || 'Chưa có') + '</div></div></div></div>';

  var short = 0;
  var list = mats.length ? '<div class="sec">Nguyên liệu sẽ trừ</div><div class="lst">' + mats.map(function (m) {
    var kho = khoDong(m) || '';
    var khongRo = !!loiKho[kho];
    var have = (tn[kho] || {})[m.item_code] || 0;
    var per = (d.qty || 1);
    var needNow = r3((m.required_qty || 0) / per * left);
    var bad = !khongRo && have < needNow - 0.0001;
    if (bad) short++;
    return '<div class="li"><div class="lt"><div class="l1">' + h(m.item_name || m.item_code) + '</div>' +
      '<div class="l2">Kho: ' + h(shortWh(kho) || 'Chưa chọn') + '</div>' +
      '<div class="l2">' + (khongRo ? 'Chưa đọc được tồn kho' : 'Tồn ' + kl(have, m.stock_uom)) + '</div></div>' +
      '<div style="text-align:right"><div class="amt"' + (bad ? ' style="color:#c93a3a"' : '') + '>' + kl(needNow, m.stock_uom) + '</div>' +
      '<div class="l2">' + h(m.stock_uom || '') + '</div></div></div>';
  }).join('') + '</div>' : '';

  var warn = '<div class="kwn">Tồn hiển thị theo kho thực tế trên dòng. Máy kiểm lại lô, hạn dùng và nguyên liệu thay thế khi ghi phiếu.</div>';
  if (Object.keys(loiKho).length) warn += '<div class="kwn">Chưa kiểm được tồn của một số kho. Tải lại để kiểm tra trước khi hoàn tất.</div>';
  if (short) warn += '<div class="kwn">Có ' + short + ' nguyên liệu gốc có tồn thấp hơn nhu cầu còn lại. Kiểm tra nguyên liệu thay thế hoặc bổ sung hàng.</div>';

  /* Nut huy va sua so (anh Viet 29/08/2026). Sua so chi hien khi lenh con
     nhap: lenh da ghi so ma doi so thi bang nguyen lieu can dung khong doi
     theo, bep lay hang theo so cu ma lam theo so moi. */
  var choHuy = d.docstatus < 2 && !(d.produced_qty > 0);
  var choSua = d.docstatus === 0;
  var hang2 = '';
  if (choSua) hang2 += '<button class="btn gh" id="mQty" style="margin-top:9px">✏️ Sửa số lượng</button>';
  if (choHuy) hang2 += '<button class="btn gh" id="mDel" style="margin-top:9px;color:#b3261e">🗑️ Huỷ lệnh này</button>';

  var b = frame('Lệnh sản xuất', head + warn + list, {
    footer: (canDo
      ? '<div class="row2"><button class="btn gh" id="mLbl">🖨️ In tem</button>' +
        '<button class="btn gr" id="mFin">✅ Hoàn tất</button></div>'
      : '<button class="btn gh" id="mLbl">🖨️ In lại tem</button>') + hang2
  });
  var nQty = document.getElementById('mQty');
  if (nQty) nQty.onclick = async function () {
    var v = await qtySheet('Sửa số lượng lệnh', d.item_name || d.production_item, d.qty, d.stock_uom);
    if (!(v > 0)) return;
    busy(1);
    try {
      var r = await api('vagabond.ke_hoach_sx.sua_so_lenh', { ten: d.name, so_luong: v });
      toast(r.ghi_chu, 6000);
      if (r.ok) return go(function () { return scrMfgView(d.name); });
    } catch (err) { toast(errMsg(err), 6000); } finally { busy(0); }
  };
  var nDel = document.getElementById('mDel');
  if (nDel) nDel.onclick = async function () {
    if (!await confirmSheet('Huỷ lệnh ' + d.name + '?',
      'Số của món sẽ được trả lại cho kế hoạch, ra lệnh mới được ngay.\n\n' +
      'Lệnh đã làm ra hàng hoặc đã chuyển nguyên liệu vào sản xuất thì máy không cho huỷ.',
      'Huỷ lệnh', 1)) return;
    busy(1);
    try {
      var r = await api('vagabond.ke_hoach_sx.huy_lenh', { ten: d.name });
      toast(r.ghi_chu, 7000);
      if (r.ok) return go(scrMfgList);
    } catch (err) { toast(errMsg(err), 7000); } finally { busy(0); }
  };
  document.getElementById('mLbl').onclick = async function () {
    busy(1);
    try {
      var it = await mfgLoadItem(d.production_item);
      /* v560: tat lo tu 30/09/2026 thi in tem theo lenh, dong lo thanh
         "Ngay: ..." cho bep dien tay (anh Viet chot 03/10/2026). */
      if (!it.has_batch_no) {
        busy(0);
        mfgL = { batch: '', lenh: d.name, item: d.production_item, name: d.item_name || d.production_item, qty: left || d.qty, uom: d.stock_uom, meta: it, pre: canDo ? 1 : 0 };
        return go(scrMfgLabel);
      }
      var bt = await mfgBatchOf(d.name);
      if (!bt) bt = await mfgMakeBatch(d.production_item, it, left || d.qty, d.name);
      busy(0);
      if (!bt) return toast('Chưa tạo được mẻ để in tem', 5000);
      mfgL = { batch: bt, item: d.production_item, name: d.item_name || d.production_item, qty: left || d.qty, uom: d.stock_uom, meta: it, pre: canDo ? 1 : 0 };
      return go(scrMfgLabel);
    } catch (err) { busy(0); toast(errMsg(err), 7000); }
  };
  if (!canDo) return;
  document.getElementById('mFin').onclick = function () { mfgChayHoanTat(d, null); };
}
/* Chia so bep go cho tung lenh con. THUAN.

   Cung mot luat voi `chia_so_luong` ben Python, co ca kiem canh hai ben.
   Rot lan luot tu lenh dau: go it hon tong thi lenh cuoi chua duoc rot van
   con nguyen so cu, lan sau ra tiep. Go NHIEU hon tong thi phan doi tra ve
   rieng - KHONG nhet vao mot lenh bat ky, vi lam vay la lam sai so cua
   phieu yeu cau ma lenh do dang neo vao. */
function mfgChiaSo(cacCon, tong) {
  var ra = [], conLai = Math.max(0, tong || 0);
  (cacCon || []).forEach(function (c) {
    var can = Math.max(0, c || 0);
    if (conLai <= 0) { ra.push(0); return; }
    var phan = can <= conLai ? can : conLai;
    ra.push(r3(phan));
    conLai = r3(conLai - phan);
  });
  return { phan: ra, doi: conLai > 0 ? r3(conLai) : 0 };
}

/* Chay mot lan hoan tat cho MOT lenh.

   Tach ra khoi man chi tiet (anh Viet 30/08/2026) de nut ✓ ngay tren hang
   danh sach dung lai DUNG mot duong: cung phep tru kho, cung cach tu lam
   ban thanh pham tuoi, cung cach ghi chenh lech giua so lam va so can. Hai
   duong ma cung mot viec thi som muon cung lech nhau, ma lech o day la
   lech but toan kho.

   Tra ve 'lai' khi da ghi so xong va man goi nen tai lai danh sach; tra ve
   0 khi bep bam huy hay co loi. */
async function mfgChayHoanTat(d, cacDvt) {
  var left = mfgConLai(d);
  if (!(left > 0)) { toast('Lệnh này đã làm đủ số rồi', 4000); return 0; }
  if (WODONE.indexOf(d.status) >= 0) { toast('Lệnh ' + (WOST[d.status] || d.status) + ' nên không hoàn tất được', 5000); return 0; }

  var hai = await mfgSheetHoanTat(left, d.stock_uom, cacDvt, d.production_item);
  if (!hai) return 0;
  var q = hai.theo_lenh;
  var can = hai.thuc_te;
  if (!q && !can) return 0;
  if (!q) q = can;
  if (q > left + 0.0001) { toast('Số làm theo lệnh không được quá số còn lại là ' + num(left) + ' ' + (d.stock_uom || '') + '. Thực tế cân dư thì ghi vào ô cân được.', 6000); return 0; }
  mfgNhoSo(d.production_item, can, hai.dvt, hai.he_so);
  return await mfgHoanTatMot(d, q, can, 0);
}

/* Phan chay that, KHONG hoi gi them ngoai hop "May lam luon giup bep".

   `imLang = 1` la che do chay theo lo: hop xac nhan da hien MOT lan cho ca
   nhom o tren roi, hoi lai tung lenh con la bat bep bam sau lan cho mot
   viec ho da duyet. Phan tu lam ban thanh pham tuoi VAN chay, chi khong
   hoi lai. */
async function mfgHoanTatMot(d, q, can, imLang) {
  var mats = d.required_items || [];
  var src = mfgKhoLenh(d);
  var ratio = (d.qty || 1) ? q / (d.qty || 1) : 1;
  var plan = [];
  busy(1);
  try { plan = await mfgFreshPlan(mats, ratio, src); } catch (e) { }
  var nvl = [];
  if (plan.length && !imLang) { try { nvl = await mfgNvlCuaKe(plan, src); } catch (e3) { nvl = []; } }
  busy(0);
  if (plan.length && !imLang) {
    var okf = await mfgSheetKe(plan, nvl, src);
    if (!okf) return 0;
  }
  busy(1);
  try {
    if (d.docstatus === 0) {
      await api('frappe.client.submit', { doc: d });
      d = await mfgDocLenh(d.name);
    }
    if (plan.length) await mfgRunFresh(plan, 1);
    var it = await mfgLoadItem(d.production_item);
    var batch = await mfgBatchOf(d.name);
    if (!batch) batch = await mfgMakeBatch(d.production_item, it, can, d.name);
    var se = await mfgPhieuTuLenh(d.name, q);
    se.set_posting_time = 1;
    se.posting_date = today();
    se.posting_time = nowStamp().slice(11);
    /* Nguyen lieu tru theo so LAM (q); thanh pham nhap kho theo so CAN
       THUC TE (can). Hai con so do MAY CHU dat (kho_san_xuat.so_hoan_tat),
       app chi gan me. Truoc 03/09/2026 app tu dat ca hai o cua phieu bang
       so can nen ERPNext khong ghi hao hut, can thieu la lenh treo mai va
       bam tiep la tru nguyen lieu lan hai.

       Insert va submit gop vao MOT yeu cau (hoan_tat_phieu): rot mang
       giua chung thi khong con phieu nhap nao roi lai khoa lenh. */
    (se.items || []).forEach(function (r) {
      if (r.is_finished_item && batch) { r.use_serial_batch_fields = 1; r.batch_no = batch; }
    });
    await mfgGhiLenh(se, q, can, d.name);
    busy(0);
    if (imLang) return 'lai';
    toast('Đã hoàn tất: trừ nguyên liệu theo ' + num(q) + ', nhập kho ' + num(can) + ' ' + (d.stock_uom || ''), 7000);
    mfgL = { batch: batch || '', lenh: batch ? '' : d.name, item: d.production_item, name: d.item_name || d.production_item, qty: can, uom: d.stock_uom, meta: it };
    go(scrMfgLabel, true);
    return 0;
  } catch (err) {
    busy(0);
    /* v655: kho bếp thiếu nguyên liệu thì hỏi bếp gửi phiếu xin kho tổng ngay
       trên hộp báo thiếu, không bắt bếp sang màn khác (phương án B). */
    if (!imLang && err && err.dongXin) {
      await mfgHoiXinKhoTong('Kho bếp chưa đủ nguyên liệu', errMsg(err), err.dongXin, err.tenLenh || d.name);
      throw err;
    }
    if (!imLang) toast(errMsg(err), 7000);
    throw err;
  }
}

/* Hoan thanh CA THE GOP bang mot lan go so.

   Anh Viet duyet 31/08/2026, y so 1: "bam mot nut tren the cha la chia so
   cho cac lenh con theo thu tu, do phai bam sau lan cho sau phieu cung
   mot mon".

   Hop xac nhan liet ke ro tung lenh con nhan bao nhieu TRUOC khi ghi so.
   But toan kho khong sua lai duoc nen bep phai nhin thay con so truoc, chu
   khong phai bam mot phat roi doc lai o so cai. */
async function mfgHoanTatNhom(g, veLai) {
  var con = (g.con || []).filter(function (c) {
    return !c.xong && (c.so_can - c.so_da) > 0.0001;
  });
  if (!con.length) return toast('Nhóm này không còn lệnh nào phải làm', 4000);
  if (con.length === 1) return mfgHoanTatNhanh(con[0].ten, g.con, veLai);

  var conLai = con.map(function (c) { return r3(c.so_can - c.so_da); });
  var tong = r3(conLai.reduce(function (a, b) { return a + b; }, 0));
  var hai = await mfgSheetHoanTat(tong, g.dvt, (con[0] || {}).cac_dvt, g.ma_mon,
    'Hoàn tất ' + con.length + ' lệnh');
  if (!hai) return;
  var q = hai.theo_lenh || hai.thuc_te;
  if (!(q > 0)) return;
  if (q > tong + 0.0001) return toast('Số làm không được quá tổng còn lại là ' + num(tong) + ' ' + (g.dvt || ''), 6000);
  var chia = mfgChiaSo(conLai, q);
  var tyLe = q > 0 ? (hai.thuc_te / q) : 1;

  /* v650 (anh Việt 12/11/2026, chọn hướng A): đọc các lệnh và kiểm nguyên liệu
     cho TỔNG số TRƯỚC khi ghi bất cứ gì. Trước đây cả nhóm bỏ qua bước kiểm,
     bếp gõ số xong mới gặp câu dịch máy của ERPNext, lệnh con có khi đã ghi.
     Kho bếp thiếu mà Kho tổng 307 đủ: gộp vào đúng một hộp xác nhận, không
     thêm bước. Kho tổng cũng thiếu: dừng, không ghi lệnh nào. */
  var docs = [];
  busy(1);
  try {
    /* v1183: đọc cả nhóm một lượt để máy chủ xếp kho đế, hộp theo đúng thứ tự ghi. */
    docs = await api('vagabond.bao_bi_sx.doc_lenh_nhom', {
      ds: JSON.stringify(con.map(function (c, k) { return { ten: c.ten, so: chia.phan[k] }; }))
    });
  } catch (e0) { busy(0); return toast('Chưa đọc được các lệnh nên máy chưa ghi gì. ' + errMsg(e0), 7000); }
  var kt, raNvl;
  try { raNvl = await mfgKiemNvlNhom(docs, chia.phan); kt = mfgPhanNvl(raNvl); }
  catch (e1) { busy(0); return toast('Chưa kiểm được nguyên liệu nên máy chưa ghi gì. Kiểm mạng rồi bấm lại.', 7000); }
  busy(0);
  if (kt.thieu.length) {
    await mfgHoiXinKhoTong('Chưa đủ nguyên liệu, máy chưa ghi lệnh nào', mfgCauThieuNhom(kt),
      mfgDongXinNhom(raNvl),
      con.map(function (c) { return c.ten; }).join(', '));
    return;
  }

  var ok = await confirmSheet('Ghi sổ ' + con.length + ' lệnh',
    'Máy chia ' + num(q) + ' ' + (g.dvt || '') + ' cho các lệnh theo thứ tự, lệnh nào chưa tới lượt thì để nguyên số cũ cho lần sau. ' +
    (Math.abs(tyLe - 1) > 0.0001 ? 'Số cân thực tế chia theo cùng tỷ lệ. ' : '') +
    'Bút toán kho ghi xong không sửa lại được.\n\n' +
    con.map(function (c, i) {
      return (chia.phan[i] > 0 ? '• ' + c.ten + ': ' + num(chia.phan[i]) + ' ' + (g.dvt || '')
        : '• ' + c.ten + ': để lần sau');
    }).join('\n') +
    ((kt.thay || []).length ? '\n\n' + mfgCauThay(kt.thay) : ''),
    'Ghi sổ ' + con.length + ' lệnh', 0);
  if (!ok) return;
  mfgNhoSo(g.ma_mon, hai.thuc_te, hai.dvt, hai.he_so);

  var xong = 0, hong = [], loiXin = null;
  for (var i = 0; i < con.length; i++) {
    if (!docs[i]) continue;
    try {
      if (await mfgHoanTatMot(docs[i], chia.phan[i], r3(chia.phan[i] * tyLe), 1) === 'lai') xong++;
    } catch (e2) {
      hong.push(con[i].ten + ': ' + errMsg(e2));
      if (e2 && e2.dongXin) loiXin = e2;
      break;
    }
  }
  if (hong.length) {
    var cauDung = (xong ? 'Đã ghi sổ ' + xong + ' lệnh, dừng ở ' : 'Chưa ghi sổ lệnh nào. ') + hong[0];
    /* v655: kho bếp vơi đi giữa lúc kiểm và lúc ghi (đơn khác vừa dùng):
       vẫn cho bếp gửi phiếu xin ngay trên hộp báo dừng. */
    if (loiXin) await mfgHoiXinKhoTong('Kho bếp chưa đủ nguyên liệu', cauDung, loiXin.dongXin, loiXin.tenLenh || '');
    else toast(cauDung, 9000);
  } else {
    toast('Đã ghi sổ ' + xong + ' lệnh, tổng ' + num(q) + ' ' + (g.dvt || ''), 6000);
  }
  if (veLai) veLai();
}

/* In tem cho ca the gop, mot lan bam.

   Anh Viet duyet 31/08/2026, y so 3. Chi di duoc duong in ngam qua QZ
   Tray: duong trinh duyet mo MOT cua so cho MOT ban in, sau lenh la sau
   cua so bung ra roi trinh duyet chan bot. Neu chua noi QZ thi noi thang
   ra chu khong im lang in thieu. */
async function mfgInTemNhom(g) {
  var con = (g.con || []).filter(function (c) { return !c.nhap; });
  if (!con.length) return toast('Nhóm này chưa có lệnh nào đã ghi sổ để in tem', 5000);
  if (!inSanSang('tem')) {
    return toast('Máy in tem chưa nối qua QZ Tray nên chỉ in được từng lệnh một. ' +
      'Mở từng lệnh rồi bấm In tem, hoặc bật QZ Tray lên rồi bấm lại.', 9000);
  }
  busy(1);
  var me = [], thieu = [];
  try {
    var it = await mfgLoadItem(g.ma_mon);
    if (!it.has_batch_no) {
      /* v560: khong co lo thi moi lenh mot xap tem theo lenh. */
      busy(0);
      var lenhs = con.map(function (c) { return { lenh: c.ten, n: Math.max(1, Math.ceil(c.so_da || c.so_can || 1)) }; });
      var tongL = lenhs.reduce(function (a, x) { return a + x.n; }, 0);
      if (!await confirmSheet('In tem cả nhóm',
        'Máy in ' + tongL + ' tem cho ' + lenhs.length + ' lệnh của món ' + g.ten_mon + ', đẩy thẳng sang máy in tem. Dòng Ngày trên tem để bếp điền tay.',
        'In ' + tongL + ' tem')) return;
      busy(1);
      for (var k = 0; k < lenhs.length; k++) {
        try { await inToTuDuongDan('tem', 'Tem HACCP', mfgTemLenhUrl(g.ma_mon, lenhs[k].lenh, lenhs[k].n), inKho('tem').rong, null); } catch (e3) { }
      }
      busy(0);
      return toast('Đã đẩy ' + tongL + ' tem sang máy in', 5000);
    }
    for (var i = 0; i < con.length; i++) {
      var b = await mfgBatchOf(con[i].ten);
      if (!b) b = await mfgMakeBatch(g.ma_mon, it, r3(con[i].so_can - con[i].so_da) || con[i].so_can, con[i].ten);
      if (b) me.push({ me: b, n: Math.max(1, Math.ceil(con[i].so_da || con[i].so_can || 1)) });
      else thieu.push(con[i].ten);
    }
  } catch (e) { busy(0); return toast(errMsg(e), 7000); }
  busy(0);
  if (!me.length) return toast('Chưa tạo được mẻ nào để in tem', 5000);
  var tong = me.reduce(function (a, x) { return a + x.n; }, 0);
  var ok = await confirmSheet('In tem cả nhóm',
    'Máy in ' + tong + ' tem cho ' + me.length + ' mẻ của món ' + g.ten_mon + ', đẩy thẳng sang máy in tem.' +
    (thieu.length ? '\n\n' + thieu.length + ' lệnh chưa tạo được mẻ nên không có tem.' : ''),
    'In ' + tong + ' tem');
  if (!ok) return;
  busy(1);
  for (var j = 0; j < me.length; j++) {
    try { await mfgPrintCho(me[j].me, me[j].n); } catch (e2) { }
  }
  busy(0);
  toast('Đã đẩy ' + tong + ' tem sang máy in', 5000);
}

async function mfgMakeBatch(code, meta, qty, woName) {
  if (!meta || !meta.has_batch_no) return null;
  var now = new Date();
  var d0 = ymdOf(now);
  var doc = {
    doctype: 'Batch', item: code, manufacturing_date: d0,
    custom_gio_san_xuat: hmOf(now),
    custom_nguoi_san_xuat: S.user || undefined,
    custom_ca_san_xuat: mfgShift(),
    custom_khu_vuc_san_xuat: mfgArea() || undefined,
    custom_dieu_kien_bao_quan: meta.custom_dieu_kien_bao_quan || undefined,
    custom_trang_thai_qc: 'Chờ kiểm',
    custom_so_tem: Math.max(1, Math.ceil(qty || 1)),
    custom_lenh_san_xuat: woName || undefined
  };
  if (meta.custom_han_dung_gio > 0) {
    var e = new Date(now.getTime() + meta.custom_han_dung_gio * 3600000);
    doc.expiry_date = ymdOf(e);
    doc.custom_gio_het_han = hmOf(e);
  } else if (meta.shelf_life_in_days > 0) {
    doc.expiry_date = addDays(d0, meta.shelf_life_in_days);
    doc.custom_gio_het_han = hmOf(now);
  }
  var b = await api('frappe.client.insert', { doc: doc });
  return b && b.name;
}

/* Phần tồn đã giữ cho các lệnh cấp trên: `giu` (của ông cha) cộng nhu cầu
   trực tiếp của lệnh này (mats x ratio). THUẦN, không sửa `giu` truyền vào.

   Codex #551 vòng 3: món chính cần cả ruột C1 lẫn bánh khuôn C2, mà C2 cũng
   ăn C1. Không giữ phần C1 của món chính thì lệnh C2 thấy 2 ruột máy vừa làm
   cho món chính là "có tồn", ăn hết, món chính báo thiếu sau khi lệnh con đã
   ghi sổ. */
/* v655 (anh Việt chọn phương án B, 13/11/2026): kho bếp thiếu nguyên liệu
   thì bếp gửi phiếu xin kho này (kho_san_xuat.xin_kho_tong), không còn lấy bù
   tự động lúc hoàn tất như v648. */
var MFG_KHO_TONG = 'Kho tổng 307 - TV';

function mfgGiuCuaLenh(mats, ratio, giu) {
  var out = {};
  Object.keys(giu || {}).forEach(function (c) { out[c] = giu[c]; });
  (mats || []).forEach(function (m) {
    var c = m.item_code;
    if (!c) return;
    out[c] = r3((out[c] || 0) + (m.required_qty || 0) * ratio);
  });
  return out;
}

/* --- Ban thanh pham lam tuoi: may tu lam noi duoi truoc khi hoan tat mon cha ---
   `giu`: tồn đã giữ cho lệnh cấp trên (xem mfgGiuCuaLenh); chỉ phần tồn vượt
   quá phần giữ mới được dùng cho lệnh này. Mỗi món trong kế hoạch mang theo
   phần giữ cho lệnh con của nó (`giu`), để mfgRunFresh và hộp xác nhận cùng
   tính một cách. */
async function mfgFreshPlan(mats, ratio, src, giu) {
  if (!mats || !mats.length) return [];
  giu = giu || {};
  var codes = mats.map(function (m) { return m.item_code; });
  var fr = await freshOf(codes);
  var fresh = codes.filter(function (c) { return fr[c]; });
  if (!fresh.length) return [];
  var bm = await bomOf(fresh);
  var tn = await stockOf(fresh, src);
  var giuCon = mfgGiuCuaLenh(mats, ratio, giu);
  var out = [];
  mats.forEach(function (m) {
    var c = m.item_code;
    if (!fr[c] || !bm[c]) return;
    var need = r3((m.required_qty || 0) * ratio);
    var co = Math.max(0, (tn[c] || 0) - (giu[c] || 0));
    var miss = r3(need - co);
    if (miss > 0.0001) out.push({
      code: c, name: m.item_name || c, uom: m.stock_uom,
      qty: miss, bom: bm[c].name, fg: src, src: src, giu: giuCon
    });
  });
  return out;
}
/* Ke hoach lam tuoi se tru nhung nguyen lieu nao, bao nhieu.

   Chi doc MOT cap cong thuc: neu trong do lai co ban thanh pham lam tuoi
   thi may van tu lam tiep, nhung hop xac nhan khong nen bay ca cay ra man
   hinh dien thoai. Cot "tồn" doc tai dung cai kho se bi tru. */
async function mfgNvlCuaKe(plan, src, capToi, goc) {
  plan = plan || [];
  if (!plan.length && !(goc && goc.length)) return [];
  var gom = {}, thu_tu = [];
  /* Cộng nguyên liệu của các công thức: ti = {tên công thức: số thành phẩm}. */
  async function cong(ti) {
    var boms = Object.keys(ti);
    if (!boms.length) return;
    var bq = {};
    (await getList('BOM', {
      fields: ['name', 'quantity'], filters: { name: ['in', boms] }, limit_page_length: 0
    })).forEach(function (b) { bq[b.name] = b.quantity || 1; });
    var dong = await inChunks(boms, 40, function (lot) {
      return getList('BOM Item', {
        parent: 'BOM',
        fields: ['parent', 'item_code', 'item_name', 'stock_qty', 'stock_uom'],
        filters: { parent: ['in', lot] }, limit_page_length: 0
      });
    });
    dong.forEach(function (r) {
      var t = (ti[r.parent] || 0) / (bq[r.parent] || 1);
      if (!t) return;
      var c = r.item_code;
      if (!gom[c]) { gom[c] = { code: c, name: r.item_name || c, uom: r.stock_uom, need: 0 }; thu_tu.push(c); }
      gom[c].need = r3(gom[c].need + (r.stock_qty || 0) * t);
    });
  }
  var ti0 = {};
  plan.forEach(function (f) { if (f.bom) ti0[f.bom] = (ti0[f.bom] || 0) + (f.qty || 0); });
  await cong(ti0);
  /* Codex #553 (P2): kiểm cả nhóm cấp đầu đi từ đúng dòng nguyên liệu lệnh sẽ
     trừ (required_items của lệnh), không trải lại công thức. */
  (goc || []).forEach(function (r) {
    var c = r.code;
    if (!c || !((r.need || 0) > 0)) return;
    if (!gom[c]) { gom[c] = { code: c, name: r.name || c, uom: r.uom, need: 0 }; thu_tu.push(c); }
    gom[c].need = r3(gom[c].need + r.need);
  });
  if (!thu_tu.length) return [];

  /* Tồn đã giữ cho món chính không tính là có cho lệnh con (cùng cách với
     mfgRunFresh; mọi món của một kế hoạch mang cùng phần giữ). */
  var giu = (plan[0] && plan[0].giu) || {};
  /* v648: ruột bánh cấp 1 (hay món làm tươi) nằm trong công thức bánh khuôn mà
     thiếu tồn thì máy cũng tự làm nốt, không phải "thiếu". Đánh dấu để hộp
     xác nhận ghi "máy làm thêm", không tô đỏ, không báo thiếu (anh Việt
     11/11/2026 xem bản vẽ). Hỏi máy chủ hỏng thì giữ cách hiện cũ.

     Codex #551 vòng 7: phần máy làm thêm đó cũng ăn nguyên liệu. Hộp phải
     cộng cả nguyên liệu của nó (tới 3 cấp như mfgRunFresh), không thì phần
     lấy kho tổng bếp đồng ý nhỏ hơn phần máy thực lấy. */
  var tn = {}, fr = {}, daMo = {};
  /* capToi: số tầng đọc. Hộp một lệnh bắt đầu từ phần máy làm (3 tầng như
     mfgRunFresh); kiểm cả nhóm bắt đầu từ món chính nên cần thêm một tầng. */
  capToi = capToi || 3;
  for (var cap = 1; cap <= capToi; cap++) {
    var moi = thu_tu.filter(function (c) { return !(c in tn); });
    if (moi.length) {
      var t1 = await stockOf(moi, src);
      moi.forEach(function (c) { tn[c] = t1[c] || 0; });
      var f1 = {};
      try { f1 = await freshOf(moi); } catch (e) { f1 = {}; }
      moi.forEach(function (c) { fr[c] = f1[c] ? 1 : 0; });
    }
    if (cap === capToi) break;
    var mo = thu_tu.filter(function (c) {
      var x = gom[c];
      return fr[c] && !daMo[c] && x.need - Math.max(0, tn[c] - (giu[c] || 0)) > 0.0001;
    });
    if (!mo.length) break;
    mo.forEach(function (c) { daMo[c] = 1; });
    var bm = {};
    try { bm = await bomOf(mo); } catch (e4) { bm = {}; }
    var ti = {};
    mo.forEach(function (c) {
      var b = bm[c] && bm[c].name;
      if (b) ti[b] = (ti[b] || 0) + r3(gom[c].need - Math.max(0, tn[c] - (giu[c] || 0)));
    });
    await cong(ti);
  }
  var ra = thu_tu.map(function (c) {
    var x = gom[c];
    x.ton = Math.max(0, (tn[c] || 0) - (giu[c] || 0));
    x.thieu = r3(Math.max(0, x.need - x.ton));
    x.tu_lam = fr[c] ? 1 : 0;
    return x;
  });
  return ra.sort(function (a, b) { return (mfgChipNvl(b).bad ? 1 : 0) - (mfgChipNvl(a).bad ? 1 : 0); });
}

/* Kho một lệnh trừ nguyên liệu, cùng luật màn Lệnh sản xuất (scrMfgView):
   lệnh có bước chuyển kho (không bỏ qua chuyển, hoặc trừ từ kho dở dang) trừ
   ở kho dở dang; còn lại trừ ở kho nguồn của lệnh. Codex #553 (P2). */
/* v1023: đọc lệnh sản xuất qua máy chủ thay frappe.client.get. Lệnh nộp trước v1023
   còn ghi kho bếp ở dòng hộp, túi; bản đọc này đã đặt theo kho nhận bánh (bao_bi_sx),
   để bước kiểm tồn, phiếu xin kho tổng khớp với kho phiếu hoàn tất sẽ trừ. */
function mfgDocLenh(ten) {
  return api('vagabond.bao_bi_sx.doc_lenh', { ten: ten });
}

/* v1023 (Codex PR 990 vòng 3): dựng phiếu hoàn tất qua máy chủ thay gọi thẳng
   make_stock_entry, để dòng hộp, túi của lệnh cũ đã mang kho nhận bánh ngay trong `se`;
   ghi hỏng vì thiếu hàng thì dòng xin kho tổng dựng từ `se` cũng đúng kho. */
function mfgPhieuTuLenh(ten, qty) {
  return api('vagabond.bao_bi_sx.phieu_tu_lenh', { work_order_id: ten, qty: qty });
}

function mfgKhoLenh(d) {
  var src = (d && d.source_warehouse) || mfg.src;
  return d && (!d.skip_transfer || d.from_wip_warehouse) && d.wip_warehouse ? d.wip_warehouse : src;
}

/* v650: nguyên liệu cho TỔNG số của cả nhóm lệnh (món chính, phần máy làm
   thêm tới 3 cấp, tồn và Kho tổng 307), cùng phép với hộp "Máy làm luôn giúp
   bếp" (mfgNvlCuaKe). docs[i] là lệnh, phan[i] là số làm của lệnh đó lần này;
   docs[i] null là lệnh chưa tới lượt.

   Codex #553: (P2) cấp đầu lấy đúng dòng nguyên liệu của lệnh (required_items)
   và đúng kho từng dòng sẽ bị trừ: kho dở dang nếu lệnh qua bước chuyển kho,
   không thì kho nguồn của dòng. (P1) phần còn thiếu sau Kho tổng thì hỏi máy
   chủ hàng thay thế đã khai bù được bao nhiêu, đúng luật lúc ghi sổ. */
async function mfgKiemNvlNhom(docs, phan) {
  var theoKho = {}, khoThuTu = [];
  function nhom(k) {
    if (!theoKho[k]) { theoKho[k] = { plan: [], goc: [] }; khoThuTu.push(k); }
    return theoKho[k];
  }
  (docs || []).forEach(function (d, i) {
    if (!d || !(phan[i] > 0)) return;
    var src = d.source_warehouse || mfg.src;
    var mats = d.required_items || [];
    if (!mats.length) { if (d.bom_no) nhom(src).plan.push({ bom: d.bom_no, qty: phan[i] }); return; }
    var ratio = phan[i] / (d.qty || 1);
    var khoLenh = mfgKhoLenh(d), quaWip = khoLenh !== src;
    mats.forEach(function (m) {
      var k = quaWip ? khoLenh : (m.source_warehouse || src);
      nhom(k).goc.push({ code: m.item_code, name: m.item_name, uom: m.stock_uom, need: r3((m.required_qty || 0) * ratio) });
    });
  });
  var ra = [];
  for (var k = 0; k < khoThuTu.length; k++) {
    var kho = khoThuTu[k];
    (await mfgNvlCuaKe(theoKho[kho].plan, kho, 4, theoKho[kho].goc)).forEach(function (x) { x.kho = kho; ra.push(x); });
  }
  var dung = ra.filter(function (x) { return !x.tu_lam; });
  if (dung.some(function (x) { return (x.thieu || 0) > 0.0001; })) {
    var dongThay = dung.map(function (x) {
      return { ma: x.code, kho: x.kho, can: x.need, thieu: r3(Math.max(0, x.thieu || 0)) };
    });
    var tt = await api('vagabond.kho_san_xuat.thay_the_cho_thieu', { dong: JSON.stringify(dongThay) });
    (tt || []).forEach(function (t) {
      ra.forEach(function (x) {
        if (x.code === t.ma && x.kho === t.kho && !x.tu_lam) { x.thay = t.bu || 0; x.thay_ds = t.thay || []; }
      });
    });
  }
  return ra;
}

/* THUẦN: chia kết quả kiểm thành phần dùng hàng thay thế đã khai và phần
   thiếu thật (v655: không còn phần lấy bù Kho tổng 307). Thiếu mà máy tự làm
   được (tu_lam) không tính, nguyên liệu của phần đó đã nằm trong danh sách. */
function mfgPhanNvl(ra) {
  var thieu = [], thay = [];
  (ra || []).forEach(function (x) {
    if (!((x.thieu || 0) > 0.0001) || x.tu_lam) return;
    var t = Math.min(x.thieu, Math.max(0, x.thay || 0));
    var con = r3(x.thieu - t);
    if (t > 0.0001) thay.push({ code: x.code, name: x.name, uom: x.uom, kho: x.kho, sl: r3(t), ds: x.thay_ds || [] });
    if (con > 0.0001) thieu.push({ code: x.code, name: x.name, uom: x.uom, kho: x.kho, can: x.need, co: x.ton, thieu: con });
  });
  return { thieu: thieu, thay: thay };
}

/* THUẦN: một dòng trong hộp xác nhận nói phần dùng hàng thay thế đã khai
   (Codex #553). Tối đa hai món rồi "và N nữa" (AGENTS.md mục 17). */
function mfgCauThay(thay) {
  thay = thay || [];
  if (!thay.length) return '';
  var dau = thay.slice(0, 2).map(function (x) {
    var ten = (x.ds || []).map(function (y) { return y.ten || y.ma; }).join(', ');
    return (ten || 'hàng thay thế') + ' ' + num(x.sl) + ' ' + (x.uom || '') + ' thay ' + x.name;
  }).join('; ');
  return 'Dùng hàng thay thế đã khai: ' + dau + (thay.length > 2 ? ' và ' + (thay.length - 2) + ' nguyên liệu nữa' : '') + '.';
}

/* THUẦN: câu hộp "chưa đủ nguyên liệu" của cả nhóm. Tối đa ba dòng món rồi
   "và N nguyên liệu nữa" (AGENTS.md mục 17: hộp không cuộn). */
function mfgCauThieuNhom(kt) {
  var t = kt.thieu || [];
  var dong = t.slice(0, 3).map(function (x) {
    return '• ' + x.name + ': thiếu ' + num(x.thieu) + ' ' + (x.uom || '') + ' (cần ' + num(x.can) + ', ' +
      (x.kho ? shortWh(x.kho) : 'kho bếp') + ' có ' + num(x.co) + ')';
  });
  if (t.length > 3) dong.push('• và ' + (t.length - 3) + ' nguyên liệu nữa');
  return 'Kho bếp và hàng thay thế đã khai chưa đủ cho số này, nên máy chưa ghi lệnh nào (kể cả phần máy làm thêm).\n' +
    dong.join('\n') + '\n\nBấm Gửi phiếu xin kho tổng: máy xin đúng phần thiếu (làm tròn lên số nguyên), Zalo báo kho. Kho tổng giao xong thì bấm Hoàn tất lại, hoặc làm số ít hơn.';
}

/* Chữ phụ và màu của một chip nguyên liệu trong hộp "Máy làm luôn giúp bếp". THUẦN.
   Thiếu mà máy tự làm được thì ghi "máy làm thêm", không đỏ; thiếu thật mới đỏ. */
function mfgChipNvl(x) {
  var thieu = (x.thieu || 0) > 0.0001;
  if (thieu && x.tu_lam) return { phu: num(x.need) + ' · máy làm thêm ' + num(x.thieu), bad: false };
  return { phu: num(x.need) + (thieu ? ' · thiếu ' + num(x.thieu) : ''), bad: thieu };
}

/* v649 (anh Việt 11/11/2026): Chốt kế hoạch đã tạo sẵn lệnh cấp 1, cấp 2. Bếp
   bấm thẳng ✓ món chính thì trước đây máy tạo lệnh MỚI cho phần cấp 1, cấp 2
   còn thiếu, lệnh cũ vẫn treo "Chưa bắt đầu"; ai bấm tiếp lệnh cũ là kho ghi dư.
   Nay máy dùng chính lệnh đang mở của cùng món, cùng kho, cùng công thức, còn
   đủ số chưa làm; không có mới tạo lệnh. THUẦN: chọn lệnh từ danh sách. */
function mfgChonLenhMo(ds, f) {
  for (var i = 0; i < (ds || []).length; i++) {
    var w = ds[i];
    var con = mfgConLai(w);
    if (w.fg_warehouse !== f.fg || w.source_warehouse !== f.src) continue;
    if (f.bom && w.bom_no && w.bom_no !== f.bom) continue;
    if (con + 0.0001 < f.qty) continue;
    return w.name;
  }
  return '';
}

async function mfgLenhChoTuLam(f) {
  /* Codex #552 P1: lọc kho, công thức ngay ở máy chủ và không cắt 20 dòng,
     không thì lệnh hợp lệ thứ 21 bị bỏ sót, máy lại tạo lệnh trùng.
     Codex #552 P2: đọc hỏng KHÔNG có nghĩa là không có lệnh mở; dừng hẳn,
     không tạo lệnh mới (tạo được là thành lệnh trùng mà bếp không biết). */
  var loc = { production_item: f.code, docstatus: 1, status: ['in', ['Not Started', 'In Process']],
    fg_warehouse: f.fg, source_warehouse: f.src };
  if (f.bom) loc.bom_no = f.bom;
  var ds;
  try {
    ds = await getList('Work Order', {
      fields: ['name', 'qty', 'produced_qty', 'process_loss_qty', 'source_warehouse', 'fg_warehouse', 'bom_no'],
      filters: loc, order_by: 'creation asc', limit_page_length: 0
    });
  } catch (e) {
    throw new Error('Chưa đọc được các lệnh đang mở của ' + (f.name || f.code) +
      ' nên máy chưa làm gì, để không tạo lệnh trùng. Kiểm mạng rồi bấm Hoàn tất lại.');
  }
  return mfgChonLenhMo(ds, f) || await mfgCreateWO(f);
}

async function mfgRunFresh(list, depth) {
  depth = depth || 1;
  for (var i = 0; i < list.length; i++) {
    var f = list[i];
    var wo = await mfgLenhChoTuLam(f);
    var d = await mfgDocLenh(wo);
    if (depth < 3) {
      /* v649: lệnh dùng lại có thể lớn hơn phần máy làm (lệnh 9 cái, máy làm 2):
         nguyên liệu của lệnh là cho cả lệnh, phải nhân tỷ lệ phần làm lúc này. */
      var tile = (d.qty && d.qty > f.qty) ? f.qty / d.qty : 1;
      var sub = await mfgFreshPlan(d.required_items || [], tile, d.source_warehouse || mfg.src, f.giu);
      if (sub.length) await mfgRunFresh(sub, depth + 1);
    }
    var it = await mfgLoadItem(f.code);
    var batch = await mfgMakeBatch(f.code, it, f.qty, wo);
    var se = await mfgPhieuTuLenh(wo, f.qty);
    (se.items || []).forEach(function (r) {
      if (r.is_finished_item && batch) { r.use_serial_batch_fields = 1; r.batch_no = batch; }
    });
    /* v648 (Codex #551, ca tich hop): lenh con ghi so QUA CUNG CUA voi mon
       chinh (hoan_tat_phieu: gio may chu, insert va submit mot yeu cau).
       Truoc day lenh con lay gio dien thoai: dien thoai nhanh vai giay la
       phieu mon chinh (gio may chu) dung TRUOC phieu nhap banh khuon, ERPNext
       bao thieu ton. Tu v648 cap 1, cap 2 deu di duong nay nen phai chot. */
    await mfgGhiLenh(se, f.qty, f.qty, wo);
  }
}

/* Ghi sổ MỘT lệnh qua cửa hoan_tat_phieu (insert và submit một yêu cầu).

   v655 (phương án B): không còn hỏi hay lấy bù Kho tổng 307. Máy chủ báo kho
   bếp thiếu thì gắn vào lỗi các dòng nguyên liệu của phiếu (dongXin) để hộp
   báo lỗi cho bếp gửi phiếu xin đúng phần thiếu; máy chủ tự đọc tồn và tính
   số xin (kho_san_xuat.xin_kho_tong). */
async function mfgGhiLenh(se, q, can, tenLenh) {
  try {
    return await api('vagabond.kho_san_xuat.hoan_tat_phieu', { phieu: se, q: q, can: can });
  } catch (e) {
    if (mfgLaLoiThieuNvl(errMsg(e))) { e.dongXin = mfgDongXinCuaPhieu(se); e.tenLenh = tenLenh || ''; }
    throw e;
  }
}

/* THUẦN: câu lỗi là câu "kho bếp chưa đủ nguyên liệu" của máy chủ
   (kho_san_xuat.cau_thieu_nvl). */
function mfgLaLoiThieuNvl(cau) {
  cau = String(cau || '');
  return cau.indexOf('Chưa hoàn tất được lệnh') >= 0 && cau.indexOf('chưa đủ nguyên liệu') >= 0;
}

/* THUẦN: dòng nguyên liệu (xuất khỏi kho bếp) của phiếu hoàn tất, theo đơn vị
   tồn kho, để máy chủ tính phần xin. Bỏ thành phẩm, phế phẩm, dòng từ Kho tổng. */
function mfgDongXinCuaPhieu(se) {
  var ra = [];
  ((se && se.items) || []).forEach(function (r) {
    if (!r.s_warehouse || r.is_finished_item || r.is_scrap_item || r.s_warehouse === MFG_KHO_TONG) return;
    var sl = r.transfer_qty || ((r.qty || 0) * (r.conversion_factor || 1));
    if (sl > 0) ra.push({ ma: r.item_code, kho: r.s_warehouse, can: r3(sl) });
  });
  return ra;
}

/* THUẦN: dòng gửi máy chủ khi xin kho tổng cho cả nhóm lệnh: MỌI nguyên liệu
   nhóm dùng (bỏ phần máy tự làm), chỉ số cần, không kèm số thiếu.

   Codex #562 (P1): trước đây app gửi số thiếu tính lúc mở hộp; tồn đổi trước
   khi bếp bấm Gửi là xin sai. Máy chủ tự đọc tồn và hàng thay thế lúc gửi; cần
   cả dòng không thiếu vì hàng thay thế cũng có thể là nguyên liệu nhóm đang
   dùng (lo_hang.bu_thay_the_nhom trừ phần đó trước). */
function mfgDongXinNhom(ra) {
  var ra2 = [];
  (ra || []).forEach(function (x) {
    if (x.tu_lam || !((x.need || 0) > 0) || !x.kho || x.kho === MFG_KHO_TONG) return;
    ra2.push({ ma: x.code, kho: x.kho, can: r3(x.need) });
  });
  return ra2;
}

/* Hộp báo kho bếp thiếu, có nút Gửi phiếu xin kho tổng. Bếp bấm thì máy chủ
   lập phiếu yêu cầu điều chuyển đúng phần thiếu và Zalo báo kho; bấm Huỷ thì
   thôi. Không ghi gì vào lệnh. */
async function mfgHoiXinKhoTong(tieuDe, cau, dong, tenLenh) {
  if (!(dong || []).length) { toast(cau, 8000); return 0; }
  var ok = await confirmSheet(tieuDe, cau, '📦 Gửi phiếu xin kho tổng');
  if (!ok) return 0;
  busy(1);
  try {
    var r = await api('vagabond.kho_san_xuat.xin_kho_tong', { dong: JSON.stringify(dong), ten_lenh: tenLenh || '' });
    busy(0);
    toast((r && r.ghi_chu) || 'Chưa có phiếu xin nào được gửi.', 9000);
    return (r && r.phieu) || [];
  } catch (e) {
    busy(0);
    toast('Chưa gửi được phiếu xin: ' + errMsg(e), 8000);
    return 0;
  }
}

/* ---------- 12c-5. Mon chua co cong thuc: khai nguyen lieu ngay tren app ---------- */
async function scrMfgDeclare() {
  mfgInitWh();
  var st = mfgD;
  if (!st) return go(scrMfgList, true);

  function draw() {
    var body = mfgWhCard() +
      '<div class="ic1"><div class="ih">' +
      (st.meta && st.meta.image ? '<img class="im3" src="' + h(st.meta.image) + '">' : '<div class="im3 im3p">🍰</div>') +
      '<div class="in">' + h(st.name) + '<div class="ig">Mã: ' + h(st.code) + '</div></div></div>' +
      '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng làm được</div>' +
      '<div class="qr"><div class="stp"><button data-fm>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" id="mdq" value="' + st.qty + '"><button data-fp>+</button></div>' +
      '<div class="uml">' + h(st.stock_uom) + '</div></div></div></div></div>' +
      '<div class="sec">Nguyên liệu đã dùng</div>' +
      (st.mats.length ? st.mats.map(function (m, i) {
        var sel = '<select class="uom" data-u="' + i + '">' + (m.uoms || [{ uom: m.stock_uom, cf: 1 }]).map(function (u) {
          return '<option value="' + h(u.uom) + '"' + (u.uom === m.uom ? ' selected' : '') + '>' + h(u.uom) + '</option>';
        }).join('') + '</select>';
        return '<div class="ic1"><div class="ih"><div class="n">' + (i + 1) + '</div>' +
          '<div class="in">' + h(m.name) + '<div class="ig">Tồn ' + num(m.ton) + ' ' + h(m.stock_uom) + '</div></div>' +
          '<div class="del" data-x="' + i + '">&times;</div></div>' +
          '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng đã dùng</div>' +
          '<div class="qr"><div class="stp"><button data-m="' + i + '">&minus;</button>' +
          '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + m.qty + '">' +
          '<button data-p="' + i + '">+</button></div>' + sel + '</div></div></div></div>';
      }).join('') : '<div class="emp" style="padding:26px"><div class="e2">Chưa khai nguyên liệu nào</div></div>') +
      '<button class="btn gh" id="mdAdd">+ Thêm nguyên liệu</button>' +
      '<div class="card" style="margin-top:12px"><div class="fld" data-sb>' +
      '<div class="fi">💾</div><div class="ft"><div class="fl">Lần sau khỏi khai lại</div>' +
      '<div class="fv">Lưu thành công thức của món này</div></div>' +
      '<div class="ck' + (st.saveBom ? ' on' : '') + '">&#10003;</div></div></div>';

    var b = frame('Khai nguyên liệu', body, {
      footer: '<button class="btn gr" id="mdGo"' + (st.mats.length ? '' : ' disabled') + '>Xong - trừ kho nguyên liệu</button>'
    });
    b.addEventListener('input', function (e) {
      var t = e.target;
      if (t.id === 'mdq') st.qty = parseFloat(t.value) || 0;
      if (t.dataset.q != null) st.mats[+t.dataset.q].qty = parseFloat(t.value) || 0;
    });
    b.addEventListener('change', function (e) {
      var t = e.target;
      if (t.dataset.u != null) {
        var m = st.mats[+t.dataset.u];
        m.uom = t.value;
        var u = (m.uoms || []).filter(function (x) { return x.uom === t.value; })[0];
        m.cf = u ? u.cf : 1;
      }
    });
    b.onclick = function (e) {
      if (mfgWhTap(e, draw)) return;
      if (e.target.closest('[data-sb]')) { st.saveBom = st.saveBom ? 0 : 1; return draw(); }
      var t = e.target.closest('[data-fm],[data-fp],[data-x],[data-m],[data-p]'); if (!t) return;
      if (t.hasAttribute('data-fm')) { st.qty = Math.max(0, r3(st.qty - 1)); document.getElementById('mdq').value = st.qty; return; }
      if (t.hasAttribute('data-fp')) { st.qty = r3(st.qty + 1); document.getElementById('mdq').value = st.qty; return; }
      if (t.dataset.x != null) { st.mats.splice(+t.dataset.x, 1); return draw(); }
      if (t.dataset.m != null) { var i = +t.dataset.m; st.mats[i].qty = Math.max(0, r3(st.mats[i].qty - 1)); var el = b.querySelector('[data-q="' + i + '"]'); if (el) el.value = st.mats[i].qty; return; }
      if (t.dataset.p != null) { var j = +t.dataset.p; st.mats[j].qty = r3(st.mats[j].qty + 1); var e2 = b.querySelector('[data-q="' + j + '"]'); if (e2) e2.value = st.mats[j].qty; }
    };
    document.getElementById('mdAdd').onclick = function () {
      mfgPickItem('Chọn nguyên liệu', null, async function (code) {
        if (code === st.code) return toast('Không thể dùng chính món đang làm làm nguyên liệu');
        if (st.mats.some(function (x) { return x.code === code; })) return toast('Nguyên liệu này đã có trong danh sách');
        busy(1);
        try {
          var it = await mfgLoadItem(code);
          var tn = await stockOf([code], mfg.src);
          var u0 = it.uoms[0] || { uom: it.stock_uom, cf: 1 };
          st.mats.push({ code: code, name: it.item_name || code, stock_uom: it.stock_uom, uom: it.stock_uom, cf: 1, uoms: it.uoms, qty: 1, ton: tn[code] || 0 });
          draw();
        } catch (err) { toast(errMsg(err)); } finally { busy(0); }
      });
    };
    document.getElementById('mdGo').onclick = mfgDeclareSubmit;
  }
  draw();
}

async function mfgDeclareSubmit() {
  var st = mfgD;
  if (!(st.qty > 0)) return toast('Chưa nhập số lượng làm được');
  if (!st.mats.length) return toast('Chưa khai nguyên liệu nào');
  if (st.mats.some(function (m) { return !(m.qty > 0); })) return toast('Có nguyên liệu chưa nhập số lượng');
  if (!mfg.src || !mfg.fg) return toast('Chưa chọn kho nguyên liệu hoặc kho thành phẩm');
  var ok = await confirmSheet('Trừ kho nguyên liệu',
    'Máy sẽ trừ ' + st.mats.length + ' nguyên liệu tại kho ' + shortWh(mfg.src) + ' và nhập ' + num(st.qty) + ' ' + st.stock_uom + ' ' + st.name + ' vào kho ' + shortWh(mfg.fg) + '. Bút toán kho không sửa lại được.',
    'Xác nhận trừ kho');
  if (!ok) return;
  busy(1);
  try {
    var batch = await mfgMakeBatch(st.code, st.meta, st.qty, '');
    var items = st.mats.map(function (m) {
      return { item_code: m.code, qty: m.qty, uom: m.uom, conversion_factor: m.cf || 1, s_warehouse: mfg.src };
    });
    var fg = { item_code: st.code, qty: st.qty, uom: st.stock_uom, conversion_factor: 1, t_warehouse: mfg.fg, is_finished_item: 1 };
    if (batch) { fg.use_serial_batch_fields = 1; fg.batch_no = batch; }
    items.push(fg);
    var doc = {
      doctype: 'Stock Entry', company: COMPANY,
      stock_entry_type: 'Manufacture', purpose: 'Manufacture', from_bom: 0,
      set_posting_time: 1, posting_date: today(), posting_time: nowStamp().slice(11),
      from_warehouse: mfg.src, to_warehouse: mfg.fg, items: items,
      remarks: 'Bếp khai nguyên liệu trên app - ' + (S.me.full_name || S.user)
    };
    var ins = await api('frappe.client.insert', { doc: doc });
    await api('frappe.client.submit', { doc: ins });
    busy(0);
    toast('Đã trừ kho nguyên liệu');
    if (st.saveBom) {
      busy(1);
      try {
        await api('frappe.client.insert', {
          doc: {
            doctype: 'BOM', item: st.code, company: COMPANY, quantity: st.qty, uom: st.stock_uom,
            currency: 'VND', is_active: 1, is_default: 1, with_operations: 0, rm_cost_as_per: 'Valuation Rate',
            items: st.mats.map(function (m) {
              return { item_code: m.code, qty: m.qty, uom: m.uom, stock_uom: m.stock_uom, conversion_factor: m.cf || 1 };
            })
          }
        });
        toast('Đã lưu công thức nháp, quản lý bếp duyệt là lần sau khỏi khai lại', 5000);
      } catch (e2) { toast('Đã trừ kho xong. Phần lưu công thức chưa được: ' + errMsg(e2), 6000); }
      busy(0);
    }
    mfgL = { batch: batch || '', lenh: '', item: st.code, name: st.name, qty: st.qty, uom: st.stock_uom, meta: st.meta };
    return go(scrMfgLabel, true);
  } catch (err) { busy(0); toast(errMsg(err), 7000); }
}

/* ---------- 12c-6. In tem HACCP ---------- */
function mfgBqText(v) {
  return v === 'Freeze' ? 'BẢO QUẢN TỦ ĐÔNG -18°C' : (v === 'Chill' ? 'BẢO QUẢN TỦ MÁT 2 - 4°C' : (v === 'Room Temp' ? 'BẢO QUẢN NHIỆT ĐỘ PHÒNG' : ''));
}
function scrMfgLabel() {
  var L = mfgL;
  if (!L) return go(scrMfgList, true);
  if (!L.n) L.n = Math.max(1, Math.ceil(L.qty || 1));
  var m = L.meta || {};
  /* v930 (Codex #914, #904): tem khong lo in qua tem_lenh.trang. Man xem
     truoc hoi may chu (tem_lenh.xem_tem, cung du_lieu_trang voi trang in) gio
     NSX va dong bao quan, de so va chu tren man trung tem in ra: lenh da xong
     thi NSX la gio lenh ghi xong; in truoc phan con lai thi lay luc in. */
  if (!L.batch && L.xem === undefined) {
    L.xem = null;
    api('vagabond.tem_lenh.xem_tem', { ma: L.item || '', lenh: L.lenh || '', truoc: L.pre ? 1 : 0 }).then(function (r) {
      if (mfgL !== L) return;
      L.xem = r || {};
      if (S.stack[S.stack.length - 1] === scrMfgLabel) scrMfgLabel();
    }).catch(function () { });
  }
  var nw = (L.xem && L.xem.luc) ? new Date(String(L.xem.luc).replace(' ', 'T')) : new Date();
  var nsx = ymdOf(nw), gsx = hmOf(nw).slice(0, 5), hsd = '', ghh = '';
  if (m.custom_han_dung_gio > 0) {
    var ex = new Date(nw.getTime() + m.custom_han_dung_gio * 3600000);
    hsd = ymdOf(ex); ghh = hmOf(ex).slice(0, 5);
  } else if (m.shelf_life_in_days > 0) {
    hsd = addDays(nsx, m.shelf_life_in_days); ghh = gsx;
  }
  var bq = L.xem ? (L.xem.bao_quan || '') : mfgBqText(m.custom_dieu_kien_bao_quan);

  function draw() {
    var body = '<div class="rcvh">' + (L.pre
      ? 'Đây là tem của mẻ này. Bếp in trước để dán cũng được, sau đó quay lại bấm Hoàn tất để trừ nguyên liệu.'
      : 'Sản xuất xong rồi. Bấm In tem để gửi sang máy in Brother, rồi dán lên từng cái bánh.') + '</div>' +
      '<div class="mtem"><div class="t1">' + h(L.name) + '</div>' +
      '<div class="t2"><b>NSX</b> ' + dmy(nsx) + ' ' + gsx +
      (hsd ? ' &nbsp; <b>HSD</b> ' + dmy(hsd) + ' ' + ghh : '') + '</div>' +
      (bq ? '<div class="bq">' + h(bq) + '</div>' : '') +
      '<div class="bcd">' + (L.batch ? h(L.batch) : 'Ngày: ..................') + '</div></div>' +
      (L.xem && L.xem.phu ? '<div class="rcvh">Chữ dị ứng dài, không vừa một tem. Mỗi cái bánh ra thêm ' + L.xem.phu + ' tem phụ: dán cạnh tem chính.</div>' : '') +
      '<div class="card"><div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số tem cần in</div>' +
      '<div class="qr"><div class="stp"><button data-m>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="numeric" id="mln" value="' + L.n + '"><button data-p>+</button></div>' +
      '<div class="uml">tem</div></div></div></div></div>' +
      '<button class="btn gh" id="mlOne" style="margin-bottom:12px">In thử 1 tem</button>';

    var b = frame('In tem HACCP', body, { footer: '<button class="btn" id="mlGo">🖨️ In ' + L.n + ' tem</button>' });
    b.addEventListener('input', function (e) { if (e.target.id === 'mln') L.n = Math.max(1, parseInt(e.target.value, 10) || 1); });
    b.onclick = function (e) {
      var t = e.target.closest('[data-m],[data-p]'); if (!t) return;
      if (t.hasAttribute('data-m')) L.n = Math.max(1, L.n - 1); else L.n = L.n + 1;
      var el = document.getElementById('mln'); if (el) el.value = L.n;
      var g = document.getElementById('mlGo'); if (g) g.textContent = '🖨️ In ' + L.n + ' tem';
    };
    document.getElementById('mlOne').onclick = function () { mfgInTem(L, 1); };
    document.getElementById('mlGo').onclick = function () { mfgInTem(L, L.n); };
  }
  draw();
}
/* v560: tem khong can lo. May chu dung tem tu ho so Mon (va ma lenh neu
   co), dong lo thanh "Ngay: ..." cho bep dien tay. Xem vagabond/tem_lenh.py. */
function mfgTemLenhUrl(ma, lenh, n, truoc) {
  return '/api/method/vagabond.tem_lenh.trang?ma=' + encodeURIComponent(ma || '') +
    (lenh ? '&lenh=' + encodeURIComponent(lenh) : '') + '&n=' + (n || 1) + (truoc ? '&truoc=1' : '') + '&trigger_print=1';
}
function mfgInTem(L, n) {
  if (L.batch) return mfgPrint(L.batch, n);
  var w = inMoCuaSoNeuCan('tem');
  if (w === 'chan') return;
  inToTuDuongDan('tem', 'Tem HACCP', mfgTemLenhUrl(L.item, L.lenh, n, L.pre), inKho('tem').rong, w);
}
function mfgTemUrl(batch, n) {
  var fmt = n > 1 ? 'Vagabond - Tem HACCP nhieu tem' : 'Vagabond - Tem HACCP';
  return '/printview?doctype=Batch&name=' + encodeURIComponent(batch) +
    '&format=' + encodeURIComponent(fmt) + '&no_letterhead=1&trigger_print=1';
}

/* In mot me va CHO in xong moi tra ve. Chi dung cho duong in ngam QZ, nen
   nguoi goi phai tu kiem `inSanSang('tem')` truoc. Co no thi in ca nhom
   moi xep hang duoc, chu `mfgPrint` ban ra roi khong doi ai. */
async function mfgPrintCho(batch, n) {
  try {
    await api('frappe.client.set_value',
      { doctype: 'Batch', name: batch, fieldname: { custom_so_tem: n } });
  } catch (e) { }
  return await inToTuDuongDan('tem', 'Tem HACCP', mfgTemUrl(batch, n),
    inKho('tem').rong, null);
}

function mfgPrint(batch, n) {
  /* Tem HACCP do may chu dung bang Print Format, khong phai app tu ve.
     Van di duoc duong in ngam: xem inToTuDuongDan o 27-in-ngam.js. */
  var w = inMoCuaSoNeuCan('tem');
  if (w === 'chan') return;
  api('frappe.client.set_value', { doctype: 'Batch', name: batch, fieldname: { custom_so_tem: n } })
    .catch(function () { })
    .then(function () {
      inToTuDuongDan('tem', 'Tem HACCP', mfgTemUrl(batch, n),
        inKho('tem').rong, w);
    });
}

/* ---------- In giấy cho bếp (v929, anh Việt 21/12/2026) ----------
   Bếp ghi giấy, chụp gửi quản lý, máy nhập. Các mẫu A4 nằm ngay trong app để
   bếp, bếp trưởng, Kế toán tự in, luôn theo dữ liệu mới nhất trên hệ thống:
   danh mục bán thành phẩm và công thức đang dùng. HTML do máy chủ dựng
   (vagabond/giay_bep.py), app chỉ mở cửa sổ in. */
var IG = { hd: [], hdDs: null, chon: [], ds: null, tp: null, soTo: 1, ngay: null, yc: null };
var IG_MAU = [
  ['so_lenh', '📋', 'Sổ lệnh sản xuất trong ngày', 'A4 ngang, mỗi bếp một tờ một ngày: bánh thành phẩm làm, số đếm được, hỏng bỏ'],
  ['so_kho', '📦', 'Sổ kho bếp trong ngày', 'Hàng huỷ, dùng nội bộ, đếm kho buổi sáng'],
  ['thu_mon', '🧪', 'Tờ thử món trống', 'Món thử lần đầu: ghi tên món, nguyên liệu, số cân, nếm ra sao rồi chụp gửi nhóm Zalo'],
  ['xuat_event', '🎉', 'Phiếu xuất làm event', 'Mỗi event một tờ: món làm, nguyên liệu lấy ra, phần dư trả kho'],
  ['danh_muc', '📚', 'Danh mục bán thành phẩm', 'Mã và tên mới nhất, dán cạnh bàn cân để bếp chép mã'],
  ['danh_muc_tp', '🎂', 'Danh mục thành phẩm', 'Mã và tên bánh theo nhóm, để bếp chép Mã món vào Sổ lệnh sản xuất'],
  ['danh_muc_nvl', '🥚', 'Danh mục nguyên liệu', 'Tên chuẩn để bếp chép đúng, không viết tắt; dán cạnh bàn cân']
];
var IG_NUT = 'display:flex;gap:12px;align-items:center;width:100%;min-height:64px;padding:10px 14px;border:1.5px solid #d7dce5;border-radius:18px;' +
  'background:#fff;color:#20242e;text-align:left;font:inherit;margin:0 0 10px;cursor:pointer';

/* Số tờ sẽ in của phiếu in sẵn. THUẦN. */
function igSoTo(soMon, soTo) { return Math.max(0, soMon | 0) * Math.max(1, Math.min(7, soTo | 0)); }

/* Bán thành phẩm chỉ cân 3 lần (anh Việt 01/01/2027): món đã cân mấy lần thì chỉ in số tờ còn thiếu. THUẦN. */
var IG_LAN = 3, IG_SO_CAI = 11;
function igTongTo(chon, soTo) {
  /* Mousse, cheesecake đủ 3 lần gom chung tờ chỉ ghi số cái, cùng số món một tờ với SO_CAI_MOI_TO ở máy chủ. */
  return Math.ceil(chon.filter(function (x) { return x.so_cai; }).length / IG_SO_CAI) + chon.filter(function (x) { return !x.so_cai; }).reduce(function (t, x) { return t + (x.tp ? igSoTo(1, soTo) : Math.min(igSoTo(1, soTo), Math.max(0, IG_LAN - (x.lan | 0)))); }, 0);
}
function igChuLan(lan, soCai) { return soCai ? 'Đủ 3 lần, chỉ ghi số cái' : 'Đã cân ' + (lan | 0) + '/' + IG_LAN; }

function igNutMau(m) {
  return '<button data-ig="' + m[0] + '" style="' + IG_NUT + '"><span style="flex:none;font-size:24px">' + m[1] + '</span>' +
    '<span style="flex:1;min-width:0"><b style="font-size:15px;display:block">' + h(m[2]) + '</b>' +
    '<span style="font-size:13px;line-height:1.4;color:#4b5563">' + h(m[3]) + '</span></span>' +
    '<span style="flex:none;font-size:14px;font-weight:700;color:#2a2c6b">In</span></button>';
}

/* Phiếu máy soạn từ Yêu cầu sản xuất (anh Việt 21/12/2026): chọn ngày nhận,
   máy cộng món trên các phiếu, bung công thức ra bán thành phẩm cần.
   Anh Việt 22/12: in tất cả thì quá nhiều giấy. Máy in Sổ kho của ngày, phần Đếm kho buổi sáng có sẵn tồn trong tủ
   (bếp cân tủ ghi tồn, đánh dấu Làm hôm nay; ảnh tờ này làm phiếu kiểm kê),
   Kế toán chọn đúng món bếp đánh dấu rồi in phiếu cân mẻ.
   Anh Việt 27/12/2026: không tự kèm tờ trống nữa, ai cần thì chọn; màn ghi rõ món nào chưa có công thức. */
var IG_YC_TRONG = [0, 5, 10, 20];

/* Chữ nút in phiếu cân mẻ món đã chọn. THUẦN. */
function igYcNutIn(soMon, soTrong) {
  if (!soMon && !soTrong) return 'Chọn món bếp làm để in';
  var p = [];
  if (soMon) p.push(soMon + ' món');
  if (soTrong) p.push(soTrong + ' tờ trống');
  return 'In phiếu cân mẻ: ' + p.join(', ');
}

/* Các lựa chọn số tờ trống: mốc cố định cộng số món chưa có công thức. THUẦN. */
function igYcMocTrong(goiY) {
  var m = IG_YC_TRONG.slice();
  if (goiY > 0 && m.indexOf(goiY) < 0) m.push(goiY);
  return m.sort(function (a, b) { return a - b; });
}

/* Chữ để so khi tìm: bỏ dấu, chữ thường. THUẦN. */
function igYcBoDau(s) {
  return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'd').toLowerCase();
}

/* Dòng có khớp chữ tìm không (tìm theo tên hoặc mã, không dấu). THUẦN. */
function igYcKhop(x, tim) {
  var t = igYcBoDau(tim).trim();
  return !t || igYcBoDau(x.ten + ' ' + (x.cac_ma || [x.ma]).join(' ')).indexOf(t) >= 0;
}

function igYcDong(x, chon, phu, tim) {
  var on = chon.indexOf(x.ma) >= 0;
  return '<button data-igycmon="' + h(x.ma) + '" data-tim="' + h(igYcBoDau(x.ten + ' ' + (x.cac_ma || [x.ma]).join(' '))) + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="display:' + (igYcKhop(x, tim) ? 'flex' : 'none') + ';align-items:center;gap:10px;width:100%;min-height:52px;' +
    'padding:6px 4px;border:0;border-top:1px solid #eef0f4;background:' + (on ? '#eef7f1' : 'transparent') + ';font:inherit;text-align:left;cursor:pointer;color:#20242e">' +
    '<span style="flex:none;width:28px;height:28px;border-radius:50%;border:2px solid ' + (on ? '#15703f' : '#b6bcc8') + ';background:' + (on ? '#15703f' : '#fff') +
      ';color:#fff;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:700">' + (on ? '✓' : '') + '</span>' +
    anhMon(x.anh) +
    '<span style="flex:1;min-width:0"><span style="display:block;font-size:14px;font-weight:600">' + h(x.ten) + '</span>' +
    '<span style="display:block;font-size:13px;color:#5a6070">' + h(phu) + '</span></span></button>';
}

/* In thành bộ theo bánh (anh Việt 27/12/2026): mỗi bánh một dòng, gộp mọi size; ma là mã size đầu, cac_ma là đủ mã.
   Chọn bếp nào thì chỉ thấy bánh có phần bếp đó làm. THUẦN. */
function igBoCuaBep(yc) {
  return (yc.bo || []).filter(function (x) { return !yc.bep || x.bep.indexOf(yc.bep) >= 0; });
}

/* Các bếp có phần làm trong ngày, giữ thứ tự máy chủ xếp cho từng bánh. THUẦN. */
function igBoCacBep(bo) {
  var ra = [];
  (bo || []).forEach(function (x) { x.bep.forEach(function (b) { if (ra.indexOf(b) < 0) ra.push(b); }); });
  var thu = ['Bếp Pastry', 'Bếp Baker'];
  return thu.filter(function (b) { return ra.indexOf(b) >= 0; }).concat(ra.filter(function (b) { return thu.indexOf(b) < 0; }).sort());
}

/* Bánh đã chọn sẽ in ở bếp đang xem. THUẦN. */
function igBoDaChon(yc) { return igBoCuaBep(yc).filter(function (x) { return yc.chonBo.indexOf(x.ma) >= 0; }); }

/* Danh sách đã chọn của chip đang xem: bộ theo bánh chọn riêng, không lẫn với phiếu rời từng món. THUẦN. */
function igYcOChon(yc) { return yc.xem === 'bo' ? 'chonBo' : 'chon'; }

/* Món đang hiện trong danh sách: loại đang xem, cả món thêm ngoài phiếu, theo chữ tìm. THUẦN. */
function igYcDangHien(yc) {
  if (yc.xem === 'bo') return igBoCuaBep(yc).filter(function (x) { return igYcKhop(x, yc.tim); }).map(function (x) { return x.ma; });
  var tp = yc.xem === 'tp';
  return ((tp ? yc.tp : yc.ds) || []).concat(yc.them.filter(function (x) { return !!x.tp === tp; }))
    .filter(function (x) { return igYcKhop(x, yc.tim); }).map(function (x) { return x.ma; });
}

/* Chọn hoặc bỏ hết món đang hiện, giữ món đã chọn ở loại kia và món đang bị chữ tìm che. THUẦN. */
function igYcDoiHet(chon, hien, them) {
  return them ? chon.concat(hien.filter(function (m) { return chon.indexOf(m) < 0; })) :
    chon.filter(function (m) { return hien.indexOf(m) < 0; });
}

/* Hai nút trên đầu danh sách (anh Việt 27/12/2026: đang phải chạm từng món). Đang tìm thì chỉ áp cho món tìm thấy. */
function igYcNutHet(yc) {
  var hien = igYcDangHien(yc), daChon = yc[igYcOChon(yc)], da = hien.filter(function (m) { return daChon.indexOf(m) >= 0; }).length;
  var tim = igYcBoDau(yc.tim).trim();
  var nut = function (id, nhan, mo) {
    return '<button class="btn gh" id="' + id + '"' + (mo ? '' : ' disabled') + ' style="flex:1;margin:0;min-height:44px;padding:4px 8px;font-size:14px' + (mo ? '' : ';opacity:.45;cursor:default') + '">' + nhan + '</button>';
  };
  return nut('igYcHet', tim ? 'Chọn ' + hien.length + ' món tìm thấy' : 'Chọn tất cả', da < hien.length) +
    nut('igYcBoHet', tim ? 'Bỏ chọn món tìm thấy' : 'Bỏ chọn tất cả', da > 0);
}

/* Tên các món trên phiếu chưa có công thức: vài món đầu, còn lại bấm mới mở (2b.17). THUẦN. */
var IG_YC_KHONG = 5;
function igYcKhongMon(yc) {
  var ds = yc.khong_mon || [];
  if (!ds.length) return '';
  var hien = yc.moKhong ? ds : ds.slice(0, IG_YC_KHONG);
  return '<div class="lb" style="font-size:13px;margin-top:12px">Món trên phiếu chưa có công thức (' + ds.length + ')</div>' +
    '<div style="font-size:13px;line-height:1.4;color:#4b5563;margin:2px 0 4px">Máy chưa in sẵn được phiếu cân mẻ cho các món này.</div>' +
    hien.map(function (x) {
      return '<div data-igyckhong style="display:flex;align-items:center;gap:10px;min-height:52px;padding:6px 4px;border-top:1px solid #eef0f4">' + anhMon(x.anh) +
        '<span style="flex:1;min-width:0;font-size:14px;font-weight:600">' + h(x.ten) + '</span></div>';
    }).join('') +
    (ds.length > hien.length ? '<button class="btn gh" id="igYcMoKhong" style="min-height:44px;font-size:14px;width:100%">Xem thêm ' + (ds.length - hien.length) + ' món</button>' : '');
}

function igYcKhung() {
  var homNay = today(), mai = ngayCong(homNay, 1), ng = IG.ngay;
  var chip = function (v, nhan) {
    return '<div class="chip' + (ng === v ? ' on' : '') + '" data-igngay="' + v + '" style="min-height:44px;font-size:14px">' + nhan + '</div>';
  };
  var yc = IG.yc, ds = '';
  if (yc && yc.ngay === ng) {
    /* 25/12/2026: thành phẩm trên phiếu cũng chọn in được. Hai loại hai chip, không xếp chung một hàng dài. */
    var chon = yc.chon, dsTp = yc.tp || [], xemTp = yc.xem === 'tp', xemBo = yc.xem === 'bo', dsMon = xemBo ? igBoCuaBep(yc) : xemTp ? dsTp : yc.ds || [];
    var themLoai = function (tp) { return yc.them.filter(function (x) { return !!x.tp === tp; }); }, them = xemBo ? [] : themLoai(xemTp);
    var loai = function (k, nhan, ds2) {
      var n = ds2.filter(function (x) { return (k === 'bo' ? yc.chonBo : chon).indexOf(x.ma) >= 0; }).length;
      return '<div class="chip' + (yc.xem === k ? ' on' : '') + '" data-igycxem="' + k + '" style="min-height:44px;font-size:14px">' +
        nhan + ' ' + (n ? n + '/' : '') + ds2.length + '</div>';
    };
    var co = yc.so_mon > 0;
    var nhom = function (c, tieu) {
      var r = dsMon.filter(function (x) { return !!x.chac === c; });
      return r.length ? '<div class="lb" style="font-size:13px;margin-top:10px">' + tieu + ' (' + r.length + ')</div>' + r.map(function (x) {
        return igYcDong(x, chon, 'Cần ' + num(x.can) + ' g' + (x.me ? ', một mẻ ' + num(x.me) + ' g' : '') + ' · ' + igChuLan(x.lan, x.so_cai), yc.tim);
      }).join('') : '';
    };
    var nutTep = function (phan, icon, ten, ta, mo, so) {
      return '<button data-igyc="' + phan + '"' + (mo ? '' : ' disabled') + ' style="' + IG_NUT + (mo ? '' : ';opacity:.55;cursor:default') + '">' +
        '<span style="flex:none;font-size:24px">' + icon + '</span><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">' + ten + '</b>' +
        '<span style="font-size:13px;line-height:1.4;color:#4b5563">' + ta + '</span></span>' +
        '<span style="flex:none;font-size:13px;font-weight:700;color:#2a2c6b;text-align:right;max-width:96px">' + h(so) + '</span></button>';
    };
    ds = nutTep('danh_sach', '📦', 'Sổ kho có sẵn tồn bán thành phẩm', 'Bếp cân tủ ghi tồn, đánh dấu món làm hôm nay; ảnh tờ này dùng làm phiếu kiểm kê',
        co, co ? yc.so_mon + ' món trên ' + yc.so_phieu + ' phiếu' : 'Không có món') +
      nutTep('so_lenh', '📋', 'Sổ lệnh sản xuất có sẵn thành phẩm', 'Có sẵn mã, tên, số cái trên phiếu, mỗi bếp một tờ; bếp chỉ ghi số đếm thật',
        yc.lenh > 0, yc.lenh > 0 ? yc.lenh + ' bánh, ' + yc.lenh_to + ' tờ' : 'Không có bánh') +
      '<b style="font-size:15px;display:block;margin-top:6px">Chọn món in phiếu cân mẻ</b>' +
      '<div class="chips" style="margin:6px 0">' + (yc.bo.length ? loai('bo', 'Theo bánh', yc.bo) : '') + loai('btp', 'Bán thành phẩm', (yc.ds || []).concat(themLoai(false))) + loai('tp', 'Thành phẩm', dsTp.concat(themLoai(true))) + '</div>' +
      (xemBo ? igBoChipBep(yc) : '') +
      '<div style="font-size:13px;line-height:1.4;color:#4b5563;margin:2px 0 4px">' + (xemBo ?
        'Mỗi bánh một bộ, mọi size chung một bộ. Thứ từ 2 bánh đã chọn cùng dùng nằm ở bộ Dùng chung, cân một lần. Mỗi bếp một xấp riêng.' : xemTp ?
        'Bánh trên phiếu Yêu cầu sản xuất. Chạm bánh cần ghi nguyên liệu; số bánh làm ra vẫn ghi Sổ lệnh sản xuất.' :
        'Nhìn ảnh Sổ kho phần 3 bếp gửi, chạm đúng các món đã đánh dấu Làm hôm nay. Máy in mỗi món một phiếu cân mẻ có sẵn công thức.') +
        (yc.du_can ? ' ' + yc.du_can + ' bán thành phẩm đã đủ 3 lần cân nên không in phiếu nữa.' : '') + '</div>' +
      (dsMon.length + them.length > 0 ? '<input id="igYcTim" type="search" placeholder="Tìm tên hoặc mã món" value="' + h(yc.tim || '') + '" ' +
        'style="width:100%;min-height:44px;font-size:16px;padding:0 12px;border:1.5px solid #d7dce5;border-radius:12px;margin:4px 0 2px;box-sizing:border-box">' +
        '<div id="igYcTimRong" class="mut" style="font-size:13px;padding:8px 0;display:' + (igYcDemKhop(dsMon.concat(them), yc.tim) ? 'none' : 'block') + '">Không có món khớp chữ tìm. Xoá chữ tìm để thấy cả danh sách.</div>' +
        '<div id="igYcHaiNut" style="display:flex;gap:8px;margin:8px 0">' + igYcNutHet(yc) + '</div>' : '') +
      (xemBo ? dsMon.map(function (x) { return igYcDong(x, yc.chonBo, x.size + (yc.bep ? '' : ' · ' + x.bep.join(', ')), yc.tim); }).join('') : xemTp ? (dsTp.length ? dsTp.map(function (x) { return igYcDong(x, chon, 'Phiếu yêu cầu ' + num(x.can) + ' ' + x.dvt, yc.tim); }).join('') :
        '<div class="emp" style="padding:8px 0"><div class="e2">Phiếu ngày này không có thành phẩm nào có công thức đang dùng.</div></div>') : dsMon.length ? nhom(true, 'Cần nhiều, từ 30% một mẻ') + nhom(false, 'Lượng nhỏ') :
        '<div class="emp" style="padding:8px 0"><div class="e2">Ngày này không có bán thành phẩm nào cần cân theo gram.</div></div>') +
      (them.length ? '<div class="lb" style="font-size:13px;margin-top:10px">Món thêm ngoài phiếu (' + them.length + ')</div>' +
        them.map(function (x) { return igYcDong(x, chon, 'Thêm ngoài phiếu Yêu cầu sản xuất', yc.tim); }).join('') : '') +
      (xemBo ? '' : '<button class="btn gh" id="igYcThem" style="min-height:44px;font-size:14px;width:100%;margin-top:8px">+ Món khác ngoài danh sách</button>') +
      igYcKhongMon(yc) +
      (xemBo ? '' : '<div class="lb" style="font-size:13px;margin-top:12px">In kèm phiếu cân mẻ trống để bếp tự ghi</div>' +
      '<div class="chips" style="margin-top:4px">' + igYcMocTrong(yc.trong | 0).map(function (k) {
        return '<div class="chip' + (yc.soTrong === k ? ' on' : '') + '" data-igyctrong="' + k + '" style="min-height:44px;font-size:14px">' + (k ? k + ' tờ' : 'Không') + '</div>';
      }).join('') + '</div>') +
      '<div class="mut" style="font-size:13px;line-height:1.5;margin-top:8px">Nút in phiếu cân mẻ nằm ở đáy màn, ghi sẵn số món đã chọn.</div>';
  } else if (yc && yc.loi && yc.ngayLoi === ng) {
    ds = '<div class="emp" style="padding:8px 0"><div class="e2">' + h(yc.loi) + '</div></div>';
  }
  return '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
    '<b style="font-size:15px;display:block">🤖 In phiếu máy soạn từ Yêu cầu sản xuất</b>' +
    '<div style="font-size:13px;line-height:1.4;color:#4b5563;margin:3px 0 8px">Chọn ngày nhận trên phiếu Yêu cầu sản xuất, máy tính bán thành phẩm cần theo công thức và soạn sẵn Sổ kho của ngày.</div>' +
    '<div class="chips">' + chip(homNay, 'Hôm nay') + chip(mai, 'Ngày mai') +
      '<div class="chip' + (ng !== homNay && ng !== mai ? ' on' : '') + '" data-igngaykhac style="min-height:44px;font-size:14px">' +
        (ng !== homNay && ng !== mai ? dmy(ng) : 'Ngày khác') + '</div></div>' +
    '<button class="btn gr" id="igYcSoan" style="min-height:48px;font-size:15px;width:100%;margin:12px 0 10px">Máy soạn phiếu ngày ' + dmy(ng) + '</button>' +
    ds + '</div>';
}

/* Hàng chip bếp của bộ theo bánh: chỉ hiện khi ngày đó có từ hai bếp cùng làm. */
function igBoChipBep(yc) {
  var bep = igBoCacBep(yc.bo);
  if (bep.length < 2) return '';
  return '<div class="chips" style="margin:6px 0">' + [''].concat(bep).map(function (b) {
    return '<div class="chip' + ((yc.bep || '') === b ? ' on' : '') + '" data-igbobep="' + h(b) + '" style="min-height:44px;font-size:14px">' +
      h(b || (bep.length === 2 ? 'Cả hai bếp' : 'Tất cả bếp')) + '</div>';
  }).join('') + '</div>';
}

/* Chữ nút in bộ theo bánh. THUẦN. */
function igBoNutIn(soBanh, bep) { return soBanh ? 'In bộ' + (bep ? ' ' + bep : '') + ': ' + soBanh + ' bánh' : 'Chọn bánh để in thành bộ'; }

/* Số dòng khớp chữ tìm. THUẦN. */
function igYcDemKhop(ds, tim) { return ds.filter(function (x) { return igYcKhop(x, tim); }).length; }

/* Nút chính dính đáy khi đã có kết quả máy soạn của ngày đang chọn. */
function igYcDay() {
  var yc = IG.yc;
  if (!yc || yc.ngay !== IG.ngay || !yc.chon) return '';
  if (yc.xem === 'bo') {
    var n = igBoDaChon(yc).length;
    return '<button class="btn" id="igYcIn" style="min-height:48px;font-size:15px"' + (n ? '' : ' disabled') + '>' + h(igBoNutIn(n, yc.bep)) + '</button>';
  }
  return '<button class="btn" id="igYcIn" style="min-height:48px;font-size:15px"' + (yc.chon.length || yc.soTrong ? '' : ' disabled') + '>' +
    h(igYcNutIn(yc.chon.length, yc.soTrong)) + '</button>';
}

/* Lọc tại chỗ khi gõ, không vẽ lại màn để ô tìm giữ con trỏ. */
function igYcLoc(tim) {
  if (!IG.yc) return;
  IG.yc.tim = tim;
  var t = igYcBoDau(tim).trim(), con = 0;
  Array.prototype.forEach.call(document.querySelectorAll('[data-igycmon]'), function (el) {
    var khop = !t || (el.getAttribute('data-tim') || '').indexOf(t) >= 0;
    el.style.display = khop ? 'flex' : 'none';
    if (khop) con++;
  });
  var r = document.getElementById('igYcTimRong');
  if (r) r.style.display = con ? 'none' : 'block';
  var n2 = document.getElementById('igYcHaiNut');
  if (n2) n2.innerHTML = igYcNutHet(IG.yc);
}

/* v942 (Codex #921 vòng 3): một dòng bán thành phẩm cho mọi ô chọn (sheet). Món chưa có ảnh vẫn có ô
   giữ chỗ 🍰 qua icon của sheet(), như anhMon trên màn. */
function igMucBtp(x) {
  return { value: x.ma, label: x.ten, phu: x.ma + (x.lan === undefined ? '' : ' · ' + igChuLan(x.lan, x.so_cai)), lan: x.lan, so_cai: x.so_cai, tim: x.ma + ' ' + x.ten, img: x.anh ? h(x.anh) : '', icon: x.anh ? '' : '🍰', anh: x.anh || '' };
}
function igTenLoai(tp) { return tp ? 'thành phẩm' : 'bán thành phẩm'; }

/* Danh sách cho ô chọn, nạp một lần mỗi loại. Lỗi thì báo và trả null. */
async function igNapDs(tp) {
  var o = tp ? 'tp' : 'ds';
  if (!IG[o]) {
    busy(1);
    try { IG[o] = ((await api('vagabond.giay_bep.' + (tp ? 'danh_sach_thanh_pham' : 'danh_sach_btp'), {})) || {}).ds || []; }
    catch (e) { toast(errMsg(e)); return null; }
    finally { busy(0); }
  }
  return IG[o];
}

async function igYcThem() {
  var yc = IG.yc, tp = yc.xem === 'tp', ds = await igNapDs(tp);
  if (!ds || IG.yc !== yc) return;
  var da = {};
  (yc.ds || []).concat(yc.tp || [], yc.them).forEach(function (x) { da[x.ma] = 1; });
  var items = ds.filter(function (x) { return !da[x.ma]; }).map(function (x) {
    return igMucBtp(x);
  });
  if (!items.length) return toast('Không còn ' + igTenLoai(tp) + ' nào khác có công thức đang dùng.');
  sheet(tp ? 'Thành phẩm khác bếp làm hôm nay' : 'Món khác bếp làm hôm nay', items, null, function (it) {
    if (IG.yc !== yc) return;
    yc.them.push({ ma: it.value, ten: it.label, anh: it.anh || '', tp: tp ? 1 : 0, lan: it.lan, so_cai: it.so_cai });
    if (yc.chon.indexOf(it.value) < 0) yc.chon.push(it.value);
    scrInGiay();
  }, 'tim');
}

async function igYcSoan() {
  var ng = IG.ngay;
  busy(1);
  try {
    var kq = await api('vagabond.giay_bep.tom_tat_ycsx', { ngay: ng });
    if (IG.ngay !== ng) return;
    kq.ngay = ng;
    kq.ds = kq.ds || []; kq.tp = kq.tp || [];
    kq.bo = kq.bo || []; kq.bep = ''; kq.chonBo = [];
    kq.xem = kq.bo.length ? 'bo' : !kq.ds.length && kq.tp.length ? 'tp' : 'btp';
    kq.chon = []; kq.them = [];
    kq.soTrong = 0; /* anh Việt 27/12/2026: không tự kèm tờ trống, kq.trong chỉ là mốc gợi ý */
    IG.yc = kq;
  } catch (e) {
    if (IG.ngay !== ng) return;
    IG.yc = { loi: 'Chưa soạn được: ' + errMsg(e), ngayLoi: ng };
  } finally { busy(0); }
  scrInGiay();
}

function scrInGiay() {
  try { var t = parseInt(localStorage.getItem('vgb_ig_so_to'), 10); if (t >= 1 && t <= 7) IG.soTo = Math.min(t, 3); } catch (e) { }
  if (!IG.ngay) IG.ngay = ngayCong(today(), 1);
  var n = igTongTo(IG.chon, IG.soTo);
  var body = '<div class="mut" style="font-size:13px;line-height:1.5;margin-bottom:10px">In ra cho bếp ghi tay. Ghi xong chụp ảnh từng tờ gửi quản lý, máy nhập lên hệ thống.</div>' +
    igNutTienDo() +
    igYcKhung() +
    '<div class="sec">Giấy ghi hằng ngày</div>' + IG_MAU.map(igNutMau).join('') +
    '<div class="sec">Phiếu cân mẻ</div>' +
    '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
      '<b style="font-size:15px;display:block">⚖️ Phiếu cân mẻ in sẵn công thức</b>' +
      '<div style="font-size:13px;line-height:1.4;color:#4b5563;margin:3px 0 10px">Có sẵn nguyên liệu và số công thức, bếp ghi số cân lấy ra thật. Bán thành phẩm: mỗi món chỉ cân 3 lần ở 3 ngày khác nhau, đủ rồi thì không còn trong danh sách. Thành phẩm: chỉ ghi nguyên liệu, số bánh làm ra vẫn ghi Sổ lệnh sản xuất.</div>' +
      (IG.chon.length ? IG.chon.map(function (x, i) {
        return '<div style="display:flex;align-items:center;gap:10px;min-height:48px;border-top:1px solid #eef0f4">' + anhMon(x.anh) +
          '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600">' + h(x.ten) + '</div>' +
          '<div style="font-size:13px;color:#5a6070">' + h((x.tp ? 'Thành phẩm' : 'Bán thành phẩm') + ' · ' + x.ma + (x.tp ? '' : ' · ' + igChuLan(x.lan, x.so_cai))) + '</div></div>' +
          '<button class="btn gh" data-igbo="' + i + '" aria-label="Bỏ ' + h(x.ten) + '" style="flex:none;width:48px;min-height:44px;padding:0;font-size:16px">✕</button></div>';
      }).join('') : '<div class="emp" style="padding:8px 0"><div class="e2">Chưa chọn món nào để cân.</div></div>') +
      '<div style="display:flex;gap:8px;margin-top:8px">' +
        '<button class="btn gh" id="igChon" style="flex:1;min-width:0;min-height:44px;font-size:14px;padding:0 6px">+ Bán thành phẩm</button>' +
        '<button class="btn gh" id="igChonTp" style="flex:1;min-width:0;min-height:44px;font-size:14px;padding:0 6px">+ Thành phẩm</button></div>' +
      '<div class="lb" style="font-size:13px;margin-top:12px">Số tờ mỗi món (3 tờ là đủ 3 lần cân)</div><div class="chips" style="margin-top:4px">' +
      [1, 3].map(function (k) {
        return '<div class="chip' + (IG.soTo === k ? ' on' : '') + '" data-igto="' + k + '" style="min-height:44px;font-size:14px">' + k + ' tờ</div>';
      }).join('') + '</div>' +
      '<button class="btn gr" id="igInSan" style="min-height:48px;font-size:15px;width:100%;margin-top:12px"' + (n ? '' : ' disabled') + '>' +
        (n ? 'In ' + n + ' tờ' : 'Chọn món để in') + '</button>' +
    '</div>' +
    igNutMau(['can_me', '📝', 'Phiếu cân mẻ trống (món mới)', 'Món chưa có trên hệ thống: dòng nguyên liệu để trống, bếp ghi tên theo Danh mục nguyên liệu và số cân']);
  body += igHdKhung();
  var day = igYcDay();
  var b = frame('In giấy cho bếp', body, day ? { footer: day } : {});
  var nIn = document.getElementById('igYcIn');
  if (nIn) nIn.onclick = function () { return nIn.getAttribute('disabled') !== null ? null : igIn(IG.yc.xem === 'bo' ? 'bo' : 'ycsx_chon'); };
  var oTim = document.getElementById('igYcTim');
  if (oTim) oTim.oninput = function () { igYcLoc(oTim.value); };
  b.onclick = function (e) {
    if (e.target.closest('#igTienDo')) return igTienDo();
    var m = e.target.closest('[data-ig]');
    if (m) return igIn(m.getAttribute('data-ig'));
    var bo = e.target.closest('[data-igbo]');
    if (bo) { IG.chon.splice(+bo.getAttribute('data-igbo'), 1); return scrInGiay(); }
    var to = e.target.closest('[data-igto]');
    if (to) {
      IG.soTo = +to.getAttribute('data-igto');
      try { localStorage.setItem('vgb_ig_so_to', String(IG.soTo)); } catch (e2) { }
      return scrInGiay();
    }
    var yc = e.target.closest('[data-igyc]');
    if (yc) return yc.getAttribute('disabled') !== null ? null : igIn('ycsx', yc.getAttribute('data-igyc'));
    var ycm = e.target.closest('[data-igycmon]');
    if (ycm && IG.yc && IG.yc.chon) {
      var mm = ycm.getAttribute('data-igycmon'), dc = IG.yc[igYcOChon(IG.yc)], vt = dc.indexOf(mm);
      if (vt >= 0) dc.splice(vt, 1); else dc.push(mm);
      return scrInGiay();
    }
    var het = e.target.closest('#igYcHet') || e.target.closest('#igYcBoHet');
    if (het && IG.yc && IG.yc.chon) {
      if (het.getAttribute('disabled') !== null) return null;
      var o = igYcOChon(IG.yc);
      IG.yc[o] = igYcDoiHet(IG.yc[o], igYcDangHien(IG.yc), het.id === 'igYcHet');
      return scrInGiay();
    }
    var bbep = e.target.closest('[data-igbobep]');
    if (bbep && IG.yc) { IG.yc.bep = bbep.getAttribute('data-igbobep'); IG.yc.tim = ''; return scrInGiay(); }
    if (e.target.closest('#igYcMoKhong') && IG.yc) { IG.yc.moKhong = 1; return scrInGiay(); }
    var yct = e.target.closest('[data-igyctrong]');
    if (yct && IG.yc) { IG.yc.soTrong = +yct.getAttribute('data-igyctrong'); return scrInGiay(); }
    var xem = e.target.closest('[data-igycxem]');
    if (xem && IG.yc) { IG.yc.xem = xem.getAttribute('data-igycxem'); IG.yc.tim = ''; return scrInGiay(); }
    if (e.target.closest('#igYcThem')) return igYcThem();
    var ngc = e.target.closest('[data-igngay]');
    if (ngc) { IG.ngay = ngc.getAttribute('data-igngay'); return scrInGiay(); }
    if (e.target.closest('[data-igngaykhac]')) {
      return hoiNgay(IG.ngay, 'Ngày nhận trên phiếu Yêu cầu sản xuất').then(function (v) { if (v) { IG.ngay = v; scrInGiay(); } });
    }
    if (e.target.closest('#igYcSoan')) return igYcSoan();
    if (e.target.closest('#igChonTp')) return igChon(1);
    if (e.target.closest('#igChon')) return igChon();
    var hbo = e.target.closest('[data-ighdbo]');
    if (hbo) { IG.hd.splice(+hbo.getAttribute('data-ighdbo'), 1); return scrInGiay(); }
    if (e.target.closest('#igHdChon')) return igHdChon();
    var hin = e.target.closest('#igHdIn');
    if (hin) return hin.getAttribute('disabled') !== null ? null : igIn('huong_dan');
    if (e.target.closest('#igInSan')) return igIn('can_me_in_san');
  };
}

function igNutTienDo() {
  return '<button id="igTienDo" style="' + IG_NUT + '"><span style="flex:none;font-size:24px">⚖️</span>' +
    '<span style="flex:1;min-width:0"><b style="font-size:15px;display:block">Tiến độ cân 3 lần</b>' +
    '<span style="font-size:13px;line-height:1.4;color:#4b5563">Mỗi bán thành phẩm chỉ cân 3 lần rồi lấy số trung bình. Xem món nào đã đủ, món nào còn thiếu.</span></span>' +
    '<span style="flex:none;font-size:14px;font-weight:700;color:#2a2c6b">Xem</span></button>';
}

/* Một món trong tiến độ: số lần, từng số, trung bình so với công thức. THUẦN. */
function igTdPhu(x) {
  var p = [x.du ? 'Đủ 3 lần, đã thôi in' : x.so ? igChuLan(x.so) : 'Chưa cân lần nào'];
  if (x.so) p.push('một mẻ ra ' + x.lan.map(function (l) { return num(l.mot_me) + ' g (' + dmy(l.ngay).slice(0, 5) + ')'; }).join(', '));
  if (x.du) p.push('trung bình ' + num(x.tb) + ' g' + (x.me ? ', công thức ' + num(x.me) + ' g' : ''));
  (x.chua || []).forEach(function (c) { p.push('Giấy ' + dmy(c.ngay).slice(0, 5) + ' chưa tính: ' + c.vi); });
  return p.join(' · ');
}

/* Màn con của scrInGiay: xem đã cân mấy lần, ghi số từ tờ máy chưa đọc được, đếm lại từ đầu. Danh sách chọn có ô tìm. */
async function igTienDo(san) {
  var kq = san;
  if (!kq) {
    busy(1);
    try { kq = await api('vagabond.can_ba_lan.tien_do', {}); } catch (e) { return toast(errMsg(e)); } finally { busy(0); }
  }
  if (!kq.ds.length) return toast('Chưa có bán thành phẩm nào có công thức đang dùng.');
  sheet('Cân 3 lần: ' + kq.du + ' món đã đủ, ' + kq.dang + ' món đang cân', kq.ds.map(function (x) {
    return { value: x.ma, label: x.ten, phu: igTdPhu(x), tim: x.ma + ' ' + x.ten + (x.du ? ' đã đủ' : x.so ? ' đang cân' : ' chưa cân'), img: x.anh ? h(x.anh) : '', icon: x.anh ? '' : (x.du ? '✅' : '🍰'), x: x };
  }), null, function (it) { if (kq.sua) igTdMon(it.x); }, 'tim');
}

async function igTdMon(x) {
  var chon = [{ k: 'ghi', nhan: 'Ghi một lần cân', mo_ta: 'Khi máy chưa đọc được tờ giấy. Chọn ngày trên giấy rồi gõ số gram một mẻ ra được.' }];
  if (x.so || x.chua.length) chon.push({ k: 'lai', nhan: 'Cân lại từ đầu', mo_ta: 'Khi đổi công thức hay số đọc sai. Các lần cũ không tính nữa, phiếu in trở lại.' });
  var k = await hoiChon(x.ten, h(igTdPhu(x)), chon, null, 1), goi = null;
  if (k === 'lai') {
    if (!(await xacNhan('Bỏ ' + x.so + ' lần đã cân của ' + x.ten + ' và đếm lại từ đầu?', 'Cân lại từ đầu', 'Cân lại'))) return;
    goi = ['can_lai', { ma: x.ma }];
  } else if (k === 'ghi') {
    var ngay = await hoiNgay(today(), 'Ngày cân trên giấy');
    if (!ngay) return;
    var g = await hoiSo(x.ten, 'Một mẻ ra bao nhiêu gram? Làm nhiều mẻ thì lấy số ô ★ chia cho số mẻ.' + (x.me ? ' Công thức đang ghi ' + num(x.me) + ' g.' : ''));
    if (!g) return;
    goi = ['ghi_tay', { ma: x.ma, ngay: ngay, mot_me: g }];
  } else return;
  busy(1);
  try {
    var kq = await api('vagabond.can_ba_lan.' + goi[0], goi[1]);
    IG.ds = null;
    toast('Đã lưu');
    igTienDo(kq);
  } catch (e) { toast(errMsg(e)); } finally { busy(0); }
}

/* Tờ Hướng dẫn chế biến (anh Việt 23/12/2026): mỗi món ghi MỘT LẦN theo mẻ lớn, chụp đủ các mặt gửi
   quản lý. Món chưa có hướng dẫn lên đầu ô chọn; món đã có hiện chip trạng thái. */
function igHdTt(tt) { return tt ? 'Đã có, ' + tt : 'Chưa có hướng dẫn'; }

function igHdKhung() {
  return '<div class="sec">Hướng dẫn chế biến</div>' +
    '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
      '<b style="font-size:15px;display:block">📖 Tờ Hướng dẫn chế biến in sẵn nguyên liệu</b>' +
      '<div style="font-size:13px;line-height:1.4;color:#4b5563;margin:3px 0 10px">Mỗi món ghi một lần theo mẻ lớn bếp làm. In hai mặt.</div>' +
      (IG.hd.length ? IG.hd.map(function (x, i) {
        return '<div style="display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 0;border-top:1px solid #eef0f4">' + anhMon(x.anh) +
          '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600">' + h(x.ten) + '</div>' +
          '<div style="font-size:13px;color:#5a6070;margin:2px 0 4px">' + h(x.ma) + '</div>' +
          '<span class="st ' + (x.tt === 'Đang dùng' ? 'g' : x.tt === 'Nháp' ? 'w' : 'n') + '" style="font-size:13px">' + h(igHdTt(x.tt)) + '</span></div>' +
          '<button class="btn gh" data-ighdbo="' + i + '" aria-label="Bỏ ' + h(x.ten) + '" style="flex:none;width:48px;min-height:44px;padding:0;font-size:16px">✕</button></div>';
      }).join('') : '<div class="emp" style="padding:8px 0"><div class="e2">Chưa chọn món nào.</div></div>') +
      '<button class="btn gh" id="igHdChon" style="min-height:44px;font-size:14px;width:100%;margin-top:8px">+ Chọn món</button>' +
      '<button class="btn gr" id="igHdIn" style="min-height:48px;font-size:15px;width:100%;margin-top:12px"' + (IG.hd.length ? '' : ' disabled') + '>' +
        (IG.hd.length ? 'In tờ hướng dẫn: ' + IG.hd.length + ' món' : 'Chọn món để in') + '</button>' +
    '</div>' +
    igNutMau(['huong_dan_trong', '📝', 'Tờ Hướng dẫn chế biến trống', 'Món chưa có công thức trên hệ thống']);
}

async function igHdChon() {
  if (!IG.hdDs) {
    busy(1);
    try { IG.hdDs = ((await api('vagabond.giay_bep.danh_sach_mon_huong_dan', {})) || {}).ds || []; }
    catch (e) { busy(0); return toast(errMsg(e)); }
    busy(0);
  }
  var da = {}; IG.hd.forEach(function (x) { da[x.ma] = 1; });
  var items = IG.hdDs.filter(function (x) { return !da[x.ma]; }).map(function (x) {
    var m = igMucBtp(x);
    m.phu = x.ma + ' · ' + igHdTt(x.trang_thai);
    m.tt = x.trang_thai;
    return m;
  });
  if (!items.length) return toast(IG.hdDs.length ? 'Đã chọn hết món.' : 'Chưa có món nào có công thức đang dùng.');
  sheet('Chọn món in tờ hướng dẫn', items, null, function (it) {
    if (IG.hd.length >= 30) return toast('Mỗi lần in tối đa 30 món. In đợt này trước rồi chọn tiếp.');
    IG.hd.push({ ma: it.value, ten: it.label, anh: it.anh || '', tt: it.tt || '' });
    scrInGiay();
  }, 'tim');
}

/* Ô chọn của Phiếu cân mẻ in sẵn. tp: chọn thành phẩm (25/12/2026), không thì bán thành phẩm. */
async function igChon(tp) {
  var loai = igTenLoai(tp), ds = await igNapDs(tp);
  if (!ds) return;
  var da = {}; IG.chon.forEach(function (x) { da[x.ma] = 1; });
  var items = ds.filter(function (x) { return !da[x.ma]; }).map(function (x) {
    return igMucBtp(x);
  });
  if (!items.length) return toast(ds.length ? 'Đã chọn hết ' + loai + '.' : 'Chưa có ' + loai + ' nào có công thức đang dùng.');
  sheet('Chọn ' + loai, items, null, function (it) {
    if (IG.chon.length >= 30) return toast('Mỗi lần in tối đa 30 món. In đợt này trước rồi chọn tiếp.');
    IG.chon.push({ ma: it.value, ten: it.label, anh: it.anh || '', tp: tp ? 1 : 0, lan: it.lan, so_cai: it.so_cai });
    scrInGiay();
  }, 'tim');
}

/* Mở cửa sổ NGAY trong cú chạm (trình duyệt chặn cửa sổ mở trễ), rồi mới gọi máy chủ. */
async function igIn(loai, phan) {
  var w = window.open('', '_blank');
  if (!w) return toast('Trình duyệt đang chặn cửa sổ in. Cho phép cửa sổ bật lên rồi bấm lại.');
  try { w.document.write('<p style="font:16px sans-serif;padding:24px">Đang chuẩn bị giấy in...</p>'); } catch (e) { }
  var tham = { loai: loai };
  if (loai === 'can_me_in_san') {
    tham.ma = JSON.stringify(IG.chon.map(function (x) { return x.ma; }));
    tham.so_to = IG.soTo;
  }
  if (loai === 'huong_dan') tham.ma = JSON.stringify(IG.hd.map(function (x) { return x.ma; }));
  try {
    var kq = loai === 'ycsx' ? await api('vagabond.giay_bep.tep_ycsx', { ngay: IG.ngay, phan: phan })
      : loai === 'bo' ? await api('vagabond.giay_bep.tep_bo_banh', { ngay: IG.yc.ngay, bep: IG.yc.bep,
        ma: JSON.stringify([].concat.apply([], igBoDaChon(IG.yc).map(function (x) { return x.cac_ma; }))) })
      : loai === 'ycsx_chon' ? await api('vagabond.giay_bep.tep_can_me_chon', { ma: JSON.stringify(IG.yc.chon), so_trong: IG.yc.soTrong, ngay: IG.yc.ngay })
      : await api('vagabond.giay_bep.tep_in', tham);
    w.document.open(); w.document.write(kq.html); w.document.close();
  } catch (e) {
    try { w.close(); } catch (e2) { }
    toast(errMsg(e));
  }
}
