/* ---------- 7. Tao moi: buoc 1 thong tin chung ---------- */
function startDraft(T) {
  S.draft = {
    T: T, type: T.key,
    schedule_date: addDays(today(), 1),
    time: T.key === 'Manufacture' ? '06:00' : '08:00',
    set_warehouse: '', set_from_warehouse: '',
    bo_phan: S.me.bo_phan || '', nguoi_yeu_cau: S.me.full_name || S.user, note: '',
    bep_nhan: '', items: [], photos: []
  };
  var pref = { Purchase: KHO_TONG, 'Material Transfer': '', Manufacture: '' };
  if (S.wh.indexOf(pref[T.key]) >= 0) S.draft.set_warehouse = pref[T.key];
  if (T.key === 'Manufacture') S.draft.bep_nhan = myKitchen() || '';
  go(scrStep1);
}

/* Phiếu mới điền sẵn món, mở từ việc mở bán món mới. mon: như buildItems nhận; o: ô ghi đè; chup: bánh chụp hình. Người dùng soát rồi mới gửi. */
async function moPhieuSan(loai, mon, o, chup) {
  startDraft(typeOf(loai));
  var d = Object.assign(S.draft, o);
  busy(1);
  try { d.items = await buildItems(mon); } catch (e) { toast(errMsg(e), 4000); }
  busy(0);
  if (S.draft !== d) return;
  var bep = (d.items[0] || {}).bep;
  if (loai === 'Manufacture' && BEP_LAM.indexOf(bep) >= 0) d.bep_nhan = bep;
  if (chup) chupDat(d, true);
  if (S.stack[S.stack.length - 1] === scrStep1) scrStep1();
  if (d.items.length) toast('Đã điền sẵn ' + d.items.length + ' món. Điền các ô còn trống rồi bấm Tiếp tục.', 4000);
}

/* v1073 (anh Việt chọn 26/12/2026 "Mở rộng Phiếu yêu cầu sản xuất"): bánh làm để chụp hình, quay phim.
   Máy điền bộ phận Marketing, kho nhận là kho thành phẩm của bếp làm. Máy chủ kiểm lại ở banh_chup_hinh.chuan. */
var MR_CHUP = 'marketing';
function mrChup(d) { return !!d && d.vgb_muc_dich === MR_CHUP; }
function mrChupNhan() { return '<span style="display:inline-block;margin-left:6px;padding:1px 7px;border-radius:9px;font-size:13px;font-weight:700;vertical-align:middle;background:#111827;color:#fff">Chụp hình, không bán</span>'; }
function chupDat(d, bat) {
  if (bat && !mrChup(d)) {
    d.truocChup = { bo_phan: d.bo_phan, set_warehouse: d.set_warehouse };
    d.vgb_muc_dich = MR_CHUP;
    d.bo_phan = DEPTS.filter(function (x) { return shortDep(x) === 'Marketing'; })[0] || d.bo_phan;
    if (BEP_LAM.indexOf(d.bep_nhan) < 0) d.bep_nhan = '';
  } else if (!bat && mrChup(d)) {
    d.vgb_muc_dich = '';
    Object.assign(d, d.truocChup || {});
  }
  if (mrChup(d)) d.set_warehouse = bepWhFg(d.bep_nhan);
}
var BEP_LAM = ['Bếp Pastry', 'Bếp Baker', 'Bếp Lab'];

var TIMES = ['05:00', '06:00', '07:00', '08:00', '09:00', '10:00', '11:00', '12:00', '14:00', '16:00', '18:00'];

function scrStep1() {
  var d = S.draft, T = d.T;
  function fld(icon, label, val, ph, act) {
    return '<div class="fld" data-a="' + act + '"><div class="fi">' + icon + '</div>' +
      '<div class="ft"><div class="fl">' + h(label) + '</div>' +
      '<div class="fv' + (val ? '' : ' ph') + '">' + h(val || ph) + '</div></div>' +
      '<div class="fc">&#8250;</div></div>';
  }
  var chup = mrChup(d);
  function chipMd(k, ten) {
    var on = (chup ? MR_CHUP : '') === k;
    return '<button type="button" data-md="' + k + '" aria-pressed="' + on + '" style="flex:1;min-width:0;min-height:44px;padding:0 8px;border-radius:12px;font-size:14px;font-weight:600;border:1.5px solid ' +
      (on ? '#111827;background:#111827;color:#fff' : '#d0d5dd;background:#fff;color:#344054') + '">' + ten + '</button>';
  }
  var html = (T.key === 'Manufacture' ? '<div class="card" style="padding:14px"><div style="font-size:13px;color:#6b7280;margin-bottom:8px">Làm bánh để</div>' +
    '<div style="display:flex;gap:8px">' + chipMd('', 'Bán') + chipMd(MR_CHUP, 'Chụp hình') + '</div>' +
    (chup ? '<div style="margin-top:10px;font-size:13px;color:#344054;line-height:1.5">Bill bếp ghi KHÔNG BÁN. Bếp làm xong bạn nhận tin, tới bếp lấy bánh. Phiếu xuất dùng được soạn sẵn, quản lý kho ghi sổ.</div>' : '') + '</div>' : '') +
    '<div class="card">' +
    (T.needFrom ? fld('📤', 'Kho xuất hàng', shortWh(d.set_from_warehouse), 'Chọn kho lấy hàng', 'from') : '') +
    (T.needFrom && laKhoCuaToi(d.set_from_warehouse) ? '<div style="margin:10px 0 0;padding:12px 14px;border-radius:14px;background:#fff6e5;color:#8a5b00;font-size:13px;line-height:1.5">Kho này do bạn phụ trách, không cần xin ai. <b onclick="vgbLapPhieuChuyen(\'' + h(d.set_from_warehouse) + '\', \'' + h(d.set_warehouse || '') + '\')" style="text-decoration:underline">Lập thẳng phiếu điều chuyển</b></div>' : '') +
    (chup ? '' : fld('📥', T.key === 'Manufacture' ? 'Kho nhận bánh' : 'Kho nhận hàng', shortWh(d.set_warehouse), 'Chọn kho nhận', 'to')) +
    (T.key === 'Manufacture' ? fld('🧑‍🍳', 'Gửi yêu cầu đến bếp', d.bep_nhan, 'Bắt buộc - chọn bếp', 'bep') : '') +
    fld('📅', 'Ngày cần', dmy(d.schedule_date), '', 'date') +
    '</div>' +
    (T.key === 'Manufacture' && !d.bep_nhan ?
      '<div style="padding:2px 16px 0;font-size:12.5px;color:#8a8f9c;line-height:1.5">Bếp nào được gửi thì bếp đó mới thấy phiếu.</div>' : '') +
    (T.hasTime ?
      '<div class="card"><div style="padding:14px 14px 4px"><div class="fl" style="font-size:12px;color:#8a8f9c;margin-bottom:8px">' + h(T.timeLabel) + ' (áp dụng cho cả phiếu)</div>' +
      '<input type="time" class="tin" id="t1time" value="' + h(hm(d.time)) + '" step="60">' +
      '<div class="tch">' + TIMES.map(function (t) { return '<span data-t="' + t + '"' + (t === hm(d.time) ? ' class="on"' : '') + '>' + t + '</span>'; }).join('') + '</div></div>' +
      '<div style="padding:10px 14px 14px;font-size:12.5px;color:#8a8f9c;line-height:1.5">Từng món có thể đổi giờ riêng ở bước sau.</div></div>'
      : '') +
    '<div class="sec">Người yêu cầu</div><div class="card">' +
    fld('🏢', 'Bộ phận yêu cầu', shortDep(d.bo_phan), 'Bắt buộc - chọn bộ phận', 'dept') +
    '<div class="fld" style="cursor:default"><div class="fi">👤</div><div class="ft">' +
    '<div class="fl">Người yêu cầu</div><div class="fv">' + h(d.nguoi_yeu_cau) + '</div></div></div>' +
    '</div>';

  var b = frame(T.title, html, { footer: '<button class="btn" id="t1next">Tiếp tục</button>' });
  var ti = document.getElementById('t1time');
  if (ti) ti.onchange = function () { d.time = hm(ti.value); scrStep1(); };
  b.onclick = function (e) {
    var md = e.target.closest('[data-md]'); if (md) { chupDat(d, md.dataset.md === MR_CHUP); return scrStep1(); }
    var t = e.target.closest('[data-t]'); if (t) { d.time = t.dataset.t; return scrStep1(); }
    var a = e.target.closest('[data-a]'); if (!a) return;
    var k = a.dataset.a;
    if (k === 'from') sheet('Kho xuất hàng', whOpts(), d.set_from_warehouse, function (o) { d.set_from_warehouse = o.value; scrStep1(); }, true);
    if (k === 'to') sheet('Kho nhận hàng', whOpts(), d.set_warehouse, function (o) { d.set_warehouse = o.value; scrStep1(); }, true);
    if (k === 'bep') {
      var bo = [];
      (chup ? BEP_LAM : BEPS).forEach(function (x) { bo.push({ value: x, label: x, icon: '🧑‍🍳' }); });
      sheet('Gửi yêu cầu đến bếp', bo, d.bep_nhan, function (o) { d.bep_nhan = o.value; if (mrChup(d)) d.set_warehouse = bepWhFg(o.value); scrStep1(); }, true);
    }
    if (k === 'dept') {
      sheet('Bộ phận yêu cầu', DEPTS.map(function (x) { return { value: x, label: shortDep(x) }; }), d.bo_phan, function (o) {
        d.bo_phan = o.value;
        /* Phiếu chụp hình do máy điền Marketing: đổi ở đây không đổi bộ phận nhớ sẵn của tài khoản. */
        if (mrChup(d)) return scrStep1();
        S.me.bo_phan = o.value;
        if (syncUser()) {
          try { localStorage.setItem('vgb_bp_' + S.user, o.value); } catch (x) { }
          api('frappe.client.set_value', { doctype: 'User', name: S.user, fieldname: 'custom_phong_ban', value: o.value }).catch(function () { });
        }
        scrStep1();
      }, true);
    }
    if (k === 'date') {
      var opts = [];
      for (var i = 0; i <= 14; i++) { var iso = addDays(today(), i); opts.push({ value: iso, label: dmy(iso) + (i === 0 ? ' (hôm nay)' : i === 1 ? ' (ngày mai)' : '') }); }
      sheet('Ngày cần hàng', opts, d.schedule_date, function (o) { d.schedule_date = o.value; scrStep1(); });
    }
  };
  document.getElementById('t1next').onclick = function () {
    if (T.needFrom && !d.set_from_warehouse) return toast('Chưa chọn kho xuất hàng');
    if (T.key === 'Manufacture' && !d.bep_nhan) return toast('Chưa chọn bếp nhận yêu cầu');
    if (!chup && !d.set_warehouse) return toast('Chưa chọn kho nhận hàng');
    if (!d.bo_phan) return toast('Chưa chọn bộ phận yêu cầu');
    go(scrStep2);
  };
}

/* ---------- 8. Buoc 2: chon hang hoa ---------- */
var pick = { group: '', q: '', cache: {}, sel: {}, nm: {}, sl: {}, allow: null, seq: 0, ton: null };
async function scrStep2() {
  var d = S.draft;
  pick.sel = {}; pick.nm = {}; pick.sl = {};
  (d.items || []).forEach(function (it) { pick.sel[it.item_code] = 1; pick.nm[it.item_code] = it.item_name; });
  pick.cache = {}; pick.group = ''; pick.q = '';
  pick.allow = leavesUnder(d.T.roots);
  pick.ton = null;
  if (d.type !== 'Manufacture') tonKhoTong(d.type).then(function (t) {
    if (S.draft !== d) return;
    pick.ton = t;
    /* Danh sách vẽ trước, số tồn về sau thì điền vào chỗ, không vẽ lại để khỏi mất chữ đang gõ. */
    document.querySelectorAll('#vgb [data-ton]').forEach(function (e) { e.innerHTML = tonDong(t, { name: e.dataset.ton, stock_uom: e.dataset.dv }); });
  }).catch(function () { });
  await drawPick(true);
}

/* dung danh sach hang hoa day du tu [{item_code, qty, uom, note, time}] */
/* v930: món Hàng cân (trái cây giao theo thùng nặng khác nhau) chỉ xin theo
   Kg hoặc Gram. Máy chủ chặn đúng luật này (vagabond/hang_can.py); ở đây chỉ
   bỏ Thùng, Rổ khỏi ô chọn để người xin không chọn nhầm rồi mới bị chặn. */
function hcLaCan(u) { var k = String(u || '').trim().toLowerCase(); return k === 'kg' || k === 'gram'; }
function hcLocDvt(us, hangCan) {
  if (!hangCan) return us;
  var can = (us || []).filter(function (u) { return hcLaCan(u.uom); });
  return can.length ? can : us;
}

/* v1021 (anh Việt 24/12/2026): xin mua chỉ dùng mã chung. Mã theo hãng vẫn lọt vào từ mẫu đơn cũ, bản
   nháp và mã vạch in trên hộp, nên đổi về mã chung ngay tại đây. Đơn vị cũ mà mã chung không có, hay
   khác hệ số, thì để trống số cho người xin gõ lại (1 Hộp 500 ml không phải 1 Hộp 1 lít). */
async function xinMaChung(reqs, existing) {
  if (S.draft.type !== 'Purchase' || !reqs.length) return reqs;
  var gom = await getList('Item', { fields: ['name', 'vgb_ma_chung', 'stock_uom'], filters: { name: ['in', reqs.map(function (r) { return r.item_code; })], vgb_ma_chung: ['is', 'set'] }, limit_page_length: 500 });
  if (!gom.length) return reqs;
  var ve = {}, kho = {}, hs = {};
  gom.forEach(function (x) { ve[x.name] = x.vgb_ma_chung; kho[x.name] = x.stock_uom; });
  var ma = Object.keys(ve).concat(Object.keys(ve).map(function (k) { return ve[k]; }));
  (await getList('Item', { fields: ['name', 'stock_uom'], filters: { name: ['in', ma] }, limit_page_length: 500 })).forEach(function (x) { kho[x.name] = x.stock_uom; hs[x.name + '|' + x.stock_uom] = 1; });
  (await getList('UOM Conversion Detail', { parent: 'Item', fields: ['parent', 'uom', 'conversion_factor'], filters: { parent: ['in', ma], parenttype: 'Item' }, limit_page_length: 1000 }))
    .forEach(function (c) { hs[c.parent + '|' + c.uom] = Number(c.conversion_factor); });
  var ra = [], theo = {};
  reqs.forEach(function (r0) {
    var cu = r0.item_code, it = (existing || []).filter(function (x) { return x.item_code === cu; })[0] || {};
    var r = Object.assign({}, r0, { qty: r0.qty || it.qty, uom: r0.uom || it.uom, note: r0.note || it.note, time: r0.time || it.time });
    if (it.item_code && !(r.qty > 0)) r.trong = 1;  // dòng đang có mà chưa nhập số: không được tự thành 1
    if (ve[cu]) {
      r.item_code = ve[cu]; r.doi = 1;
      var a = hs[cu + '|' + r.uom], b = hs[ve[cu] + '|' + r.uom];
      if (r.uom && !(kho[cu] === kho[ve[cu]] && a && Math.abs(a - b) < 1e-6)) r.goLai = 1;
    }
    var co = theo[r.item_code];
    if (!co) { theo[r.item_code] = r; ra.push(r); return; }
    /* Hai mã cũ về cùng một mã chung: cùng đơn vị thì cộng, khác thì gõ lại. */
    if (!co.uom && !r.uom) return;
    co.doi = 1;
    if (!co.goLai && !r.goLai && !co.trong && !r.trong && r.uom === co.uom) co.qty = (Number(co.qty) || 0) + (Number(r.qty) || 0);
    else { co.goLai = 1; co.uom = co.uom || r.uom; }
  });
  return ra;
}

/* Phiếu đang soạn còn mã theo hãng (bản nháp mở lại chép nguyên danh sách, không qua buildItems) thì đổi
   ngay trên phiếu. Trả 1 khi có đổi. Người dùng gõ thêm trong lúc đọc máy chủ thì thôi, bước sau soát lại. */
async function mcSoat(d) {
  if (d.type !== 'Purchase' || !(d.items || []).length) return 0;
  var hoi = function () { return d.items.map(function (it) { return { item_code: it.item_code }; }); };
  /* Bỏ ô mua (đơn vị gợi ý đọc bù, dvmTai) khỏi phép so: máy điền, không phải người dùng gõ. */
  var chup = function () { return JSON.stringify(d.items, function (k, v) { return k === 'mua' ? undefined : v; }); };
  var truoc = chup(), sau = await xinMaChung(hoi(), d.items);
  if (!sau.some(function (r) { return r.doi; })) return 0;
  var moi = await buildItems(hoi(), d.items);
  if (chup() !== truoc) return 0;
  d.items = moi;
  return 1;
}
/* Trước khi sang bước sau hay lưu. Đọc hỏng thì cho đi tiếp: máy chủ còn đổi mã lúc lưu (hang_duoc_mua.py). */
async function mcDung(d) {
  busy(1);
  try {
    if (!(await mcSoat(d))) return false;
    toast('Có món đã gom về mã chung. Xem lại số lượng rồi bấm Tiếp tục.', 5000);
    return true;
  } catch (e) { return false; } finally { busy(0); }
}

var KHO_TONG = 'Kho tổng 307 - TV';
/* Tồn Kho tổng 307 theo mã, một nguồn cho màn Chọn hàng hoá và bước nhập số lượng (anh Việt 24/12/2026:
   lúc tìm món phải thấy ngay kho còn bao nhiêu). Xin mua thì mã chung cộng cả tồn đang nằm ở các mã theo
   hãng đã gom, chỉ cộng khi cùng đơn vị kho. */
async function tonKhoTong(loai) {
  var kq = await Promise.all([
    getList('Bin', { fields: ['item_code', 'actual_qty', 'stock_uom'], filters: { warehouse: KHO_TONG, actual_qty: ['!=', 0] }, limit_page_length: 0 }),
    loai === 'Purchase' ? getList('Item', { fields: ['name', 'vgb_ma_chung'], filters: { vgb_ma_chung: ['is', 'set'] }, limit_page_length: 0 }) : []]);
  var ton = {}, dv = {};
  kq[0].forEach(function (x) { ton[x.item_code] = Number(x.actual_qty) || 0; dv[x.item_code] = x.stock_uom; });
  var con = kq[1].filter(function (m) { return ton[m.name] > 0; });
  /* _ma: mã chung đang nằm ở những mã nào, để phiếu chuyển kho lấy đúng mã đang có hàng. */
  ton._ma = {};
  if (con.length) {
    var kho = {};
    (await getList('Item', { fields: ['name', 'stock_uom'], filters: { name: ['in', con.map(function (m) { return m.vgb_ma_chung; })] }, limit_page_length: 0 }))
      .forEach(function (x) { kho[x.name] = x.stock_uom; });
    con.forEach(function (m) {
      var c = m.vgb_ma_chung;
      if (!kho[c] || kho[c] !== dv[m.name]) return;
      var o = ton._ma[c] = ton._ma[c] || {};
      if (!Object.keys(o).length && ton[c] > 0) o[c] = ton[c];
      o[m.name] = ton[m.name];
      ton[c] = Math.max(ton[c] || 0, 0) + ton[m.name];
    });
  }
  return ton;
}
/* Dòng tồn dưới tên món. Chưa đọc được thì để trống, không báo hết oan. */
function tonDong(ton, it) {
  if (!ton) return '';
  var n = ton[it.name] || 0;
  return n > 0 ? '<span style="color:#15803d;font-weight:600">Kho tổng còn ' + num(n) + ' ' + h(it.stock_uom) + '</span>'
    : '<span style="color:#b45309">Kho tổng hết</span>';
}

async function buildItems(reqs, existing) {
  var d = S.draft;
  existing = existing || [];
  reqs = await xinMaChung(reqs, existing);
  existing = existing.filter(function (it) { return !reqs.some(function (r) { return r.doi && r.item_code === it.item_code; }); });
  var codes = reqs.map(function (r) { return r.item_code; });
  var keep = existing.filter(function (it) { return codes.indexOf(it.item_code) >= 0; });
  var have = keep.map(function (it) { return it.item_code; });
  var need = codes.filter(function (c) { return have.indexOf(c) < 0; });
  if (need.length) {
    var meta = await getList('Item', { fields: ['name', 'item_name', 'stock_uom', 'purchase_uom', 'item_group', 'image', 'custom_bep_phu_trach', 'vgb_hang_can'], filters: { name: ['in', need] }, limit_page_length: 500 });
    var conv = await getList('UOM Conversion Detail', { parent: 'Item', fields: ['parent', 'uom', 'conversion_factor'], filters: { parent: ['in', need], parenttype: 'Item' }, limit_page_length: 500 });
    var mua = await dvmLay(d, need);
    var bm = await tonKhoTong(d.type);
    var rq = {}; reqs.forEach(function (r) { rq[r.item_code] = r; });
    meta.forEach(function (m) {
      var us = conv.filter(function (c) { return c.parent === m.name; }).map(function (c) { return { uom: c.uom, cf: c.conversion_factor }; });
      if (!us.some(function (u) { return u.uom === m.stock_uom; })) us.unshift({ uom: m.stock_uom, cf: 1 });
      us = hcLocDvt(us, m.vgb_hang_can);
      var r = rq[m.name] || {};
      var gy = mua[m.name];
      /* v1172: xin chuyển kho thì theo đơn vị KHO. Lấy đơn vị mua làm sẵn là 300 cái thành 300 thùng. */
      var dfl = d.type === 'Material Transfer' ? m.stock_uom : gy && us.some(function (u) { return u.uom === gy.dvt; }) ? gy.dvt : (m.purchase_uom && us.some(function (u) { return u.uom === m.purchase_uom; })) ? m.purchase_uom
        : (m.vgb_hang_can && us.some(function (u) { return u.uom === 'Kg'; }) ? 'Kg' : m.stock_uom);
      /* Codex #910: mẫu hay nháp cũ ghi Thùng cho món hàng cân thì không giữ số cũ (1 Thùng không phải 1 Kg):
         để trống số lượng, nhắc gõ lại số kí; phiếu chưa gõ thì nút Tiếp tục báo "Có món chưa nhập số lượng". */
      var boDvt = !!(r.goLai || (m.vgb_hang_can && r.uom && !us.some(function (u) { return u.uom === r.uom; })));
      var uom = (r.uom && us.some(function (u) { return u.uom === r.uom; })) ? r.uom : dfl;
      var cf = (us.filter(function (u) { return u.uom === uom; })[0] || { cf: 1 }).cf;
      keep.push({
        item_code: m.name, item_name: m.item_name, image: m.image || '',
        item_group: m.item_group || '', bep: m.custom_bep_phu_trach || '',
        stock_uom: m.stock_uom, uom: uom, cf: cf, uoms: us, hc: m.vgb_hang_can ? 1 : 0, mua: gy || null,
        qty: boDvt || r.trong ? 0 : (r.qty > 0 ? r.qty : 1), boDvt: boDvt ? r.uom : '', time: hm(r.time || d.time), note: r.note || '', ton: bm[m.name] || 0
      });
    });
  }
  keep.sort(function (a, b2) { return codes.indexOf(a.item_code) - codes.indexOf(b2.item_code); });
  return keep;
}

/* lay hang hoa tu mau don da luu */
async function loadTemplate() {
  var d = S.draft;
  var tpls = [];
  busy(1);
  try {
    tpls = await getList('VGB Order Template', { fields: ['name', 'template_name', 'items_json', 'bo_phan'], filters: { request_type: d.type }, limit_page_length: 100, order_by: 'template_name' });
  } catch (e) { busy(0); return toast(errMsg(e)); }
  busy(0);
  if (!tpls.length) return toast('Chưa có mẫu nào cho loại phiếu này');
  /* bang chon mau tu dung, moi dong co nut doi ten va xoa (Uyen/De yeu cau 07/08) */
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Mẫu đơn đã lưu</b><div class="x">&times;</div></div>' +
    '<div style="padding:2px 14px 6px;display:flex;gap:8px"><input class="nt" placeholder="Tìm nhanh..." style="height:46px;padding:0 12px;flex:1"></div>' +
    '<div style="padding:0 14px 6px;color:#a0a6b4;font-size:12.5px">Bấm tên mẫu để lấy món vào phiếu. Mẫu dùng chung cả tiệm, xoá là mất với mọi người.</div>' +
    '<div class="shl"></div>';
  var lst = box.querySelector('.shl');
  var q0 = '';
  function veDs() {
    var f = tpls.filter(function (t) { return vgbKhop([t.template_name, t.bo_phan], q0); }); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    lst.innerHTML = f.length ? f.map(function (t) {
      var i = tpls.indexOf(t);
      return '<div class="shi" data-i="' + i + '"><span>📋</span>' +
        '<span style="flex:1;min-width:0">' + h(t.template_name) +
        (t.bo_phan ? '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(t.bo_phan) + '</div>' : '') + '</span>' +
        '<button class="nt" data-s="' + i + '" title="Đổi tên mẫu" style="height:40px;width:46px;flex:none;font-size:16px;cursor:pointer">✏️</button>' +
        '<button class="nt" data-x="' + i + '" title="Xoá mẫu" style="height:40px;width:46px;flex:none;font-size:16px;cursor:pointer;margin-left:6px;color:#b91c1c">🗑️</button></div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy</div></div>';
  }
  veDs();
  ov.appendChild(box); document.body.appendChild(ov);
  var tim = box.querySelector('input');
  tim.oninput = function () { q0 = (tim.value || '').toLowerCase(); veDs(); };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = async function (e) {
    var bs = e.target.closest('[data-s]');
    if (bs) {
      var ts = tpls[+bs.dataset.s];
      var nm2 = await promptSheet('Đổi tên mẫu "' + ts.template_name + '"', ts.template_name);
      if (!nm2 || nm2 === ts.template_name) return;
      busy(1);
      try {
        await api('frappe.client.set_value', { doctype: 'VGB Order Template', name: ts.name, fieldname: 'template_name', value: nm2 });
        ts.template_name = nm2; veDs(); toast('Đã đổi tên mẫu');
      } catch (err) { toast(errMsg(err), 4200); } finally { busy(0); }
      return;
    }
    var bx = e.target.closest('[data-x]');
    if (bx) {
      var tx = tpls[+bx.dataset.x];
      var chac = await confirmSheet('Xoá mẫu "' + tx.template_name + '"?', 'Mẫu dùng chung cả tiệm, xoá rồi là mất với mọi người, không lấy lại được.', 'Xoá mẫu', true);
      if (!chac) return;
      busy(1);
      try {
        await api('frappe.client.delete', { doctype: 'VGB Order Template', name: tx.name });
        tpls.splice(tpls.indexOf(tx), 1); veDs(); toast('Đã xoá mẫu "' + tx.template_name + '"');
      } catch (err) { toast(errMsg(err), 4200); } finally { busy(0); }
      return;
    }
    var r = e.target.closest('.shi'); if (!r) return;
    var t = tpls[+r.dataset.i];
    var arr = [];
    try { arr = JSON.parse(t.items_json || '[]'); } catch (e2) { }
    if (!arr.length) return toast('Mẫu này không có hàng hoá');
    dong();
    busy(1);
    try {
      d.items = await buildItems(arr, d.items);
      (d.items || []).forEach(function (it) { pick.sel[it.item_code] = 1; pick.nm[it.item_code] = it.item_name; });
      toast('Đã lấy ' + arr.length + ' món từ mẫu ' + t.template_name);
      go(scrStep3);
    } catch (err) { toast(errMsg(err)); } finally { busy(0); }
  };
}
function selInner() {
  var selc = Object.keys(pick.sel).filter(function (k) { return pick.sel[k]; });
  if (!selc.length) return '';
  return '<div class="selh">Đã chọn (' + selc.length + ')</div><div class="sell">' +
    selc.map(function (c) {
      return '<div class="selc" data-r="' + h(c) + '">' + h(pick.nm[c] || c) + '<span>&times;</span></div>';
    }).join('') + '</div>';
}
function paintSel() {
  var n = Object.keys(pick.sel).filter(function (k) { return pick.sel[k]; }).length;
  var w = document.getElementById('selw');
  if (w) { w.innerHTML = selInner(); w.style.display = n ? '' : 'none'; }
  var bt = document.getElementById('p2next');
  if (bt) { bt.disabled = !n; bt.textContent = 'Tiếp tục' + (n ? ' (' + n + ')' : ''); }
}
async function drawPick(fetch) {
  var d = S.draft;
  var key = pick.group || '*';
  var qs = (pick.q || '').trim();
  var qk = qs.length >= 2 ? 'q|' + key + '|' + qs.toLowerCase() : null;
  var ck = qk || key;
  if ((qk && !pick.cache[qk]) || (!qk && fetch && !pick.cache[key])) {
    var myq = ++pick.seq;
    if (!qk) frame('Chọn hàng hoá', '<div class="emp"><div class="e1">⏳</div></div>');
    var f = { disabled: 0, has_variants: 0 };
    if (pick.group) f.item_group = pick.group;
    else if (pick.allow && pick.allow.length) f.item_group = ['in', pick.allow];
    /* v1021: chỉ hiện mã chung, mã theo hãng đã gom thì ẩn (hang_duoc_mua.py). */
    if (d.type === 'Purchase') { f.is_purchase_item = 1; f.vgb_ma_chung = ['is', 'not set']; }
    var ar = { fields: ['name', 'item_name', 'item_group', 'stock_uom', 'image'], filters: f, limit_page_length: 500, order_by: 'item_name' };
    if (qk) ar.limit_page_length = 300;
    var res = [];
    /* v583: tim theo tung tu, bo dau, bo dau cau o may chu (timList). Ca that
       De 06/10/2026: go "chocolatine mini" khong ra "Bánh Chocolatine, Mini size". */
    try { res = qk ? await timList('Item', qs, ['name', 'item_name'], ar) : await getList('Item', ar); } catch (e) { toast(errMsg(e)); }
    if (myq !== pick.seq) return;
    pick.cache[ck] = res;
  }
  var all = pick.cache[ck] || [];
  all.forEach(function (it) { if (!pick.nm[it.name]) pick.nm[it.name] = it.item_name; });
  var q = qs.toLowerCase();
  var rows = qk ? all.slice(0, 300)
    : all.filter(function (it) { return vgbKhop([it.item_name, it.name], q); }).slice(0, 300); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
  var nsel = Object.keys(pick.sel).filter(function (k) { return pick.sel[k]; }).length;
  var selHtml = '<div class="selw" id="selw"' + (nsel ? '' : ' style="display:none"') + '>' + selInner() + '</div>';
  var html = '<div class="card"><div class="fld" data-g><div class="fi">🏷️</div><div class="ft">' +
    '<div class="fl">Nhóm hàng hoá</div><div class="fv">' + h(pick.group || 'Tất cả') + '</div></div><div class="fc">&#8250;</div></div></div>' +
    srchBox('pq', 'Tìm theo tên, hãng hoặc mã', pick.q, true) + selHtml +
    (d.type === 'Manufacture' ? '<button class="btn gh" id="p2goi" style="margin-bottom:9px">✨ Gợi ý từ hệ thống</button>' : '') +
    '<button class="btn gh" id="p2tpl" style="margin-bottom:12px">📋 Lấy từ mẫu đã lưu</button>' +
    (rows.length ? '<div class="lst">' + rows.map(function (it) {
      return '<div class="li" data-c="' + h(it.name) + '">' +
        (it.image ? '<img class="im" src="' + h(it.image) + '" loading="lazy">' : '<div class="im imp">🍰</div>') +
        '<div class="lt"><div class="l1">' + h(it.item_name) + '</div>' +
        '<div class="l2">Mã: ' + h(it.name) + ' &middot; ' + h(it.stock_uom) + '</div>' +
        (d.type === 'Manufacture' ? '' : '<div class="l2" style="font-size:13px" data-ton="' + h(it.name) + '" data-dv="' + h(it.stock_uom) + '">' + tonDong(pick.ton, it) + '</div>') + '</div>' +
        '<div class="ck' + (pick.sel[it.name] ? ' on' : '') + '">&#10003;</div></div>';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">🔎</div><div class="e2">Không tìm thấy hàng hoá</div></div>');

  var b = frame('Chọn hàng hoá', html, { footer: '<button class="btn" id="p2next"' + (nsel ? '' : ' disabled') + '>Tiếp tục' + (nsel ? ' (' + nsel + ')' : '') + '</button>' });
  var pq = document.getElementById('pq');
  var tmr = null;
  pq.oninput = function () { pick.q = pq.value; clearTimeout(tmr); tmr = setTimeout(function () { drawPick(false); }, 260); };
  document.getElementById('pqscan').onclick = async function () {
    var added = 0, miss = 0;
    await scanBarcode(async function (code) {
      var ic = null;
      try { ic = await itemByBarcode(code); if (ic) ic = (await xinMaChung([{ item_code: ic }]))[0].item_code; } catch (e) { }
      if (!ic) { miss++; return '❌ Không có hàng hoá cho mã ' + code; }
      if (pick.sel[ic]) return '• Đã có trong danh sách: ' + (pick.nm[ic] || ic);
      if (!pick.nm[ic]) {
        try {
          var mm = await getList('Item', { fields: ['name', 'item_name'], filters: { name: ic }, limit_page_length: 1 });
          if (mm && mm.length) pick.nm[ic] = mm[0].item_name;
        } catch (e) { }
      }
      pick.sel[ic] = 1; added++;
      return '✅ ' + (pick.nm[ic] || ic) + '  (đã thêm ' + added + ')';
    });
    if (added) { await drawPick(false); toast('Đã thêm ' + added + ' món từ mã vạch'); }
    else if (miss) toast('Không tìm thấy hàng hoá có mã vạch này');
  };
  document.getElementById('p2tpl').onclick = function () { loadTemplate(); };
  var bgy = document.getElementById('p2goi');
  if (bgy) bgy.onclick = function () { goiYSheet(); };
  b.onclick = function (e) {
    if (e.target.closest('[data-g]')) {
      var gl = (pick.allow && pick.allow.length) ? pick.allow : S.groups;
      var opts = [{ value: '', label: 'Tất cả' }].concat(gl.map(function (g) { return { value: g, label: g }; }));
      return sheet('Nhóm hàng hoá', opts, pick.group, function (o) { pick.group = o.value; pick.q = ''; drawPick(true); }, true);
    }
    var rm = e.target.closest('[data-r]');
    if (rm) {
      var rc = rm.dataset.r;
      pick.sel[rc] = 0;
      var row = document.querySelector('#vgb .li[data-c="' + rc.replace(/"/g, '\\"') + '"]');
      if (row) row.querySelector('.ck').classList.remove('on');
      return paintSel();
    }
    var r = e.target.closest('[data-c]'); if (!r) return;
    var c = r.dataset.c;
    pick.sel[c] = pick.sel[c] ? 0 : 1;
    r.querySelector('.ck').classList.toggle('on', !!pick.sel[c]);
    paintSel();
  };
  document.getElementById('p2next').onclick = async function () {
    var codes = Object.keys(pick.sel).filter(function (k) { return pick.sel[k]; });
    busy(1);
    try {
      d.items = await buildItems(codes.map(function (c) { return { item_code: c, qty: pick.sl[c] }; }), d.items);
      go(scrStep3);
    } catch (err) { toast(errMsg(err)); } finally { busy(0); }
  };
}

/* ---------- 8b. Goi y so tu he thong (v285) ----------

Anh Viet 23/08/2026: Loan Anh lap phieu YCSX ma khong co goi y so nao tu he.
Ba nguon so nam san trong he ma khong ai noi chung lai: kiem banh theo ngay,
kiem banh theo mua, va hop dong da len voi khach.

May chu chot so (may chu la noi duy nhat biet du ba nguon), man hinh chi bay
ra cho nguoi doc va sua. So goi y luon SUA DUOC: goi y sai mot lan ma khong
sua duoc thi lan sau khong ai bam nua.
*/
function goiYDong(x, i) {
  var ng = (x.nguon || []).map(function (n) {
    return '<div style="color:#8a8f9c;font-size:12px;margin-top:3px;line-height:1.45">' +
      '<b style="color:#5a6070;font-weight:600">' + h(n.nhan || '') + '</b>' +
      (n.so ? ' &middot; ' + n.so : '') +
      (n.giai_thich ? '<br>' + h(n.giai_thich) : '') + '</div>';
  }).join('');
  return '<div class="shi" style="align-items:flex-start;padding-top:12px;padding-bottom:12px" data-gi="' + i + '">' +
    '<div class="ck' + (x._on ? ' on' : '') + '" data-gt="' + i + '" style="flex:none;margin-top:2px">&#10003;</div>' +
    '<span style="flex:1;min-width:0">' + h(x.ten_banh || x.ma_hang) +
    '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">Mã: ' + h(x.ma_hang) + '</div>' + ng + '</span>' +
    '<input class="nt" type="text" data-oso="1" min="1" inputmode="numeric" data-gq="' + i + '" value="' + (x._sl || x.can) +
    '" style="height:44px;width:74px;flex:none;text-align:center;padding:0 6px">' +
    '</div>';
}
async function goiYSheet() {
  var d = S.draft;
  var kq = null;
  busy(1);
  try { kq = await api('vagabond.goi_y_ycsx.goi_y', { ngay: d.schedule_date }); }
  catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0);
  var ds = (kq && kq.dong) || [];
  var km = (kq && kq.khong_ma) || [];
  var gc = (kq && kq.ghi_chu) || [];
  if (!ds.length && !km.length) {
    return toast('Ngày ' + dmy(d.schedule_date) + ' hệ thống chưa thấy món nào thiếu' +
      (gc.length ? '. ' + gc[0] : ''), 5200);
  }
  ds.forEach(function (x) { x._on = 1; x._sl = x.can; });

  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Gợi ý cho ngày ' + h(dmy(d.schedule_date)) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:0 14px 8px;color:#a0a6b4;font-size:12.5px;line-height:1.5">' +
    'Số lấy từ đơn đã đặt, đã trừ tồn và phần bếp đã lên. Sửa được trước khi thêm vào phiếu.</div>' +
    (gc.length ? '<div style="margin:0 14px 10px;padding:11px 13px;border-radius:12px;background:#fff6e5;color:#8a5b00;font-size:12.5px;line-height:1.5">' +
      gc.map(function (c) { return h(c); }).join('<br>') + '</div>' : '') +
    '<div class="shl" id="gyl"></div>' +
    (km.length ? '<div style="padding:4px 14px 0"><div class="selh">Món không có mã hàng (' + km.length + ')</div>' +
      '<div style="padding:10px 13px;border-radius:12px;background:#f4f5f7;color:#5a6070;font-size:12.5px;line-height:1.6">' +
      'Phiếu YCSX bắt buộc mỗi dòng một mã hàng, nên mấy món này máy không tự thêm được. ' +
      'Mở mã hàng cho món rồi thêm, hoặc ghi vào ô Ghi chú của phiếu.<br><br>' +
      km.map(function (k) {
        return '&bull; <b>' + h(k.ten_mon) + '</b> &times; ' + h(String(k.so_luong)) + ' ' + h(k.dvt || '') +
          '<br><span style="color:#a0a6b4">' + h(k.nhan || '') + (k.trang_thai ? ' &middot; ' + h(k.trang_thai) : '') + '</span>';
      }).join('<br>') + '</div></div>' : '') +
    '<div style="padding:12px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<button class="btn" id="gyok"' + (ds.length ? '' : ' disabled') + '>Thêm vào phiếu</button></div>';
  var lst = box.querySelector('#gyl');
  function ve() {
    lst.innerHTML = ds.length ? ds.map(goiYDong).join('') :
      '<div class="emp"><div class="e2">Không có món nào thiếu</div></div>';
    var b = document.getElementById('gyok');
    var n = ds.filter(function (x) { return x._on; }).length;
    if (b) { b.disabled = !n; b.textContent = n ? 'Thêm ' + n + ' món vào phiếu' : 'Chưa chọn món nào'; }
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = function (e) {
    var t = e.target.closest('[data-gt]'); if (!t) return;
    var x = ds[+t.dataset.gt]; x._on = x._on ? 0 : 1;
    t.classList.toggle('on', !!x._on); ve();
  };
  lst.oninput = function (e) {
    var q = e.target.closest('[data-gq]'); if (!q) return;
    var x = ds[+q.dataset.gq];
    var v = parseInt(q.value, 10);
    x._sl = (v > 0) ? v : 0;
    if (!x._on && x._sl > 0) { x._on = 1; ve(); }
  };
  document.getElementById('gyok').onclick = function () {
    var them = 0;
    ds.forEach(function (x) {
      if (!x._on || !(x._sl > 0)) return;
      pick.sel[x.ma_hang] = 1;
      pick.sl[x.ma_hang] = x._sl;
      if (x.ten_banh) pick.nm[x.ma_hang] = x.ten_banh;
      /* v964: nhớ món này của những đơn đặt trước nào, lưu phiếu thì các đơn đó thành Đã lên YCSX. */
      d.donDat = d.donDat || {};
      d.donDat[x.ma_hang] = ((kq.don || {})[x.ma_hang] || []).slice();
      d.donBu = d.donBu || {};
      d.donBu[x.ma_hang] = Number((kq.don_bu || {})[x.ma_hang]) || 0;
      them++;
    });
    dong();
    if (!them) return toast('Chưa chọn món nào');
    drawPick(false);
    toast('Đã thêm ' + them + ' món từ gợi ý, số lượng điền sẵn ở bước sau');
  };
}

/* ---------- v1143 Đơn vị mua gợi ý (anh Việt 28/12/2026) ----------
   Món chưa khai đơn vị mua thì phiếu xin lấy đơn vị kho, bếp xin 3 chai thành 3 ML. Máy chủ
   (vagabond/don_vi_mua.py) gợi ý đơn vị hay mua; số xin quá nhỏ thì nhắc, vẫn gửi được. Tiền tố dvm. */
async function dvmLay(d, ma) {
  if ((d.type !== 'Purchase' && d.type !== 'Material Transfer') || !ma.length) return {};
  try { return (await api('vagabond.don_vi_mua.goi_y', { ma_hang: JSON.stringify(ma) })).mon || {}; } catch (e) { return {}; }
}

/* THUẦN: số xin dưới một phần mười của một đơn vị mua. Cùng phép với nghi_nham ở máy chủ. */
function dvmNghi(d, it) {
  var y = it.mua, cf = it.cf > 0 ? it.cf : 1;
  return !!((d.type === 'Purchase' || d.type === 'Material Transfer') && y && it.qty > 0 && y.he_so > cf && it.qty * cf < 0.1 * y.he_so &&
    (it.uoms || []).some(function (u) { return u.uom === y.dvt; }));
}

/* THUẦN: xin chuyển kho theo đơn vị lớn mà gấp hơn mười lần mức thường ngày. Cùng phép với
   phieu_xin.nghi_nham ở máy chủ. */
function dvmLon(d, it) {
  var moc = d.type === 'Material Transfer' ? (ddNho(d).moc || {})[it.item_code] : 0;
  return !!(moc > 0 && it.cf > 1 && it.qty * it.cf > 10 * moc);
}

function dvmKhoi(d, it, i) {
  if (dvmLon(d, it)) return '<div class="tw"><div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00">' +
    '<b>Kiểm lại đơn vị: đang xin ' + num(it.qty) + ' ' + h(it.uom) + ', là ' + num(it.qty * it.cf) + ' ' + h(it.stock_uom) + '.</b><div>Số này gấp nhiều lần tồn và các lần chuyển trước.</div>' +
    '<button type="button" class="btn gh" data-dvmkho="' + i + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Đổi thành ' + num(it.qty) + ' ' + h(it.stock_uom) + '</button></div></div>';
  if (!dvmNghi(d, it)) return '';
  return '<div class="tw"><div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00">' +
    '<b>Kiểm lại đơn vị: đang xin ' + num(it.qty) + ' ' + h(it.uom) + '.</b><div>Món này thường mua theo ' + h(it.mua.dvt) + ', 1 ' + h(it.mua.dvt) + ' = ' + num(it.mua.he_so) + ' ' + h(it.stock_uom) + '.</div>' +
    '<button type="button" class="btn gh" data-dvmdoi="' + i + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Đổi thành ' + num(it.qty) + ' ' + h(it.mua.dvt) + '</button></div></div>';
}

/* Vẽ lại riêng khối nhắc của một món, không vẽ lại cả màn để ô đang gõ giữ con trỏ. */
function dvmVe(b, d, i) {
  var o = b.querySelector('[data-dvm="' + i + '"]');
  if (o && d.items[i]) o.innerHTML = dvmKhoi(d, d.items[i], i);
}

/* Bản nháp lưu từ trước chưa có gợi ý thì đọc bù. */
async function dvmTai(b, d) {
  var thieu = d.items.filter(function (it) { return it.mua === undefined; });
  if ((d.type !== 'Purchase' && d.type !== 'Material Transfer') || !thieu.length) return;
  var mon = await dvmLay(d, thieu.map(function (it) { return it.item_code; }));
  thieu.forEach(function (it) { it.mua = mon[it.item_code] || null; });
  if (S.draft === d) d.items.forEach(function (it, i) { dvmVe(b, d, i); });
}

/* Hỏi lại một lần trước khi sang bước sau. Vẫn đi tiếp được. */
async function dvmHoi(d) {
  var ds = d.items.filter(function (it) { return dvmNghi(d, it) || dvmLon(d, it); });
  if (!ds.length) return true;
  return confirmSheet('Kiểm lại đơn vị?', ds.slice(0, 4).map(function (it) {
    if (dvmLon(d, it)) return it.item_name + ': đang xin ' + num(it.qty) + ' ' + it.uom + ', là ' + num(it.qty * it.cf) + ' ' + it.stock_uom + '.';
    return it.item_name + ': đang xin ' + num(it.qty) + ' ' + it.uom + ', thường mua theo ' + it.mua.dvt + ' ' + num(it.mua.he_so) + ' ' + it.stock_uom + '.';
  }).join('\n') + (ds.length > 4 ? '\nvà ' + (ds.length - 4) + ' món nữa.' : '') + '\n\nBấm Huỷ để sửa. Đúng số thì đi tiếp.', 'Đúng số, tiếp tục');
}

/* ---------- 9. Buoc 3: danh sach da chon ---------- */
function qdText(it) {
  return (it.uom === it.stock_uom || !(it.cf > 0) || it.cf === 1)
    ? '1 ' + it.uom + ' (gốc)'
    : '1 ' + it.uom + ' = ' + num(it.cf) + ' ' + it.stock_uom;
}
function setQty(b, i, v) {
  var el = b.querySelector('[data-q="' + i + '"]');
  if (el) el.value = v;
}
function scrStep3() {
  var d = S.draft, T = d.T;
  var rows = d.items.map(function (it, i) {
    var uomSel = '<select class="uom" data-u="' + i + '">' + (it.uoms || [{ uom: it.stock_uom, cf: 1 }]).map(function (u) {
      return '<option value="' + h(u.uom) + '"' + (u.uom === it.uom ? ' selected' : '') + '>' + h(u.uom) + '</option>';
    }).join('') + '</select>';
    var img = it.image ? '<img class="im3" src="' + h(it.image) + '" alt="">' : '<div class="im3 im3p">🍰</div>';
    var qd = h(qdText(it));
    return '<div class="ic1">' +
      '<div class="ih"><div class="n">' + (i + 1) + '</div>' + img +
      '<div class="in">' + h(it.item_name) + '<div class="ig">Mã: ' + h(it.item_code) + '</div></div>' +
      '<div class="del" data-x="' + i + '" title="Xoá món này">&times;</div></div>' +
      '<div class="stk"><div><div class="s1">Tồn kho tổng 307</div><div class="s2">' + num(it.ton) + ' ' + h(it.stock_uom) + '</div></div>' +
      '<div><div class="s1">Quy đổi</div><div class="s2">' + qd + '</div></div></div>' +
      '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng đặt' +
      (it.hc ? ' <b class="lbw">' + (it.boDvt && !(it.qty > 0) ? 'mẫu ghi ' + h(it.boDvt) + ', gõ lại số kí' : 'hàng cân, xin theo kí') + '</b>'
        : it.boDvt && !(it.qty > 0) ? ' <b class="lbw">trước ghi ' + h(it.boDvt) + ', gõ lại số lượng</b>' : '') + '</div>' +
      '<div class="qr"><div class="stp"><button data-m="' + i + '">&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + it.qty + '"><button data-p="' + i + '">+</button></div>' + uomSel + '</div></div></div>' +
      '<div data-dvm="' + i + '">' + dvmKhoi(d, it, i) + '</div>' +
      '<div data-dcxo="' + i + '">' + dcxKhoi(d, it, i) + '</div>' +
      (T.hasTime ?
        '<div class="tw"><div class="lb">' + h(T.timeLabel) + '</div>' +
        '<input type="time" class="tin" data-t="' + i + '" value="' + h(hm(it.time)) + '" step="60">' +
        '<div class="tch">' + TIMES.map(function (t) { return '<span data-tc="' + i + '_' + t + '"' + (t === hm(it.time) ? ' class="on"' : '') + '>' + t + '</span>'; }).join('') + '</div></div>'
        : '') +
      ddKhoi(d, it) +
      '<div class="tw"><textarea class="nt" rows="2" data-n="' + i + '" placeholder="Ghi chú cho món này...">' + h(it.note) + '</textarea></div>' +
      '</div>';
  }).join('');
  var b = frame('Danh sách đã chọn', (d.items.length ? rows : '<div class="emp"><div class="e1">🧺</div><div class="e2">Chưa chọn món nào</div></div>') +
    '<button class="btn gh" id="s3add" style="margin-top:4px">+ Thêm hàng hoá</button>' +
    (d.items.length ? '<button class="btn gh" id="s3tpl" style="margin-top:9px">💾 Lưu danh sách này thành mẫu</button>' : ''),
    { footer: '<button class="btn" id="s3next"' + (d.items.length ? '' : ' disabled') + '>Tiếp tục</button>' });

  b.addEventListener('input', function (e) {
    var t = e.target;
    if (t.dataset.q != null) { d.items[+t.dataset.q].qty = parseFloat(t.value) || 0; dvmVe(b, d, +t.dataset.q); }
    if (t.dataset.n != null) { d.items[+t.dataset.n].note = t.value; }
    if (t.dataset.t != null) { var i = +t.dataset.t; var tv = hm(t.value); d.items[i].time = tv; syncChips(b, i, tv); }
  });
  b.addEventListener('change', function (e) {
    var t = e.target;
    if (t.dataset.u != null) {
      var i = +t.dataset.u, it = d.items[i];
      it.uom = t.value;
      var u = (it.uoms || []).filter(function (x) { return x.uom === t.value; })[0];
      it.cf = u ? u.cf : 1;
      var card = t.closest('.ic1');
      var cell = card ? card.querySelectorAll('.stk .s2')[1] : null;
      if (cell) { cell.textContent = qdText(it); dvmVe(b, d, i); } else { scrStep3(); }
    }
  });
  b.addEventListener('click', function (e) {
    var nh = e.target.closest('[data-ddnhac]');
    if (nh) return ddNhac(nh);
    var dv = e.target.closest('[data-dvmdoi],[data-dvmkho]');
    if (dv) {
      var veKho = dv.dataset.dvmkho != null, md = d.items[+(veKho ? dv.dataset.dvmkho : dv.dataset.dvmdoi)], cuon = b.scrollTop;
      md.uom = veKho ? md.stock_uom : md.mua.dvt; md.cf = veKho ? 1 : md.mua.he_so;
      scrStep3();
      var bm = document.getElementById('vgbBody');
      if (bm) bm.scrollTop = cuon;
      return;
    }
    var t = e.target.closest('[data-x],[data-m],[data-p],[data-tc]'); if (!t) return;
    if (t.dataset.x != null) {
      var sc = b.scrollTop;
      d.items.splice(+t.dataset.x, 1);
      scrStep3();
      var nb = document.getElementById('vgbBody');
      if (nb) nb.scrollTop = sc;
      return;
    }
    if (t.dataset.m != null) { var i = +t.dataset.m; d.items[i].qty = Math.max(0, Math.round((d.items[i].qty - 1) * 1000) / 1000); dvmVe(b, d, i); return setQty(b, i, d.items[i].qty); }
    if (t.dataset.p != null) { var j = +t.dataset.p; d.items[j].qty = Math.round((d.items[j].qty + 1) * 1000) / 1000; dvmVe(b, d, j); return setQty(b, j, d.items[j].qty); }
    if (t.dataset.tc != null) {
      var p = t.dataset.tc.split('_'); var k = +p[0];
      d.items[k].time = p[1];
      b.querySelector('[data-t="' + k + '"]').value = p[1];
      syncChips(b, k, p[1]);
    }
  });
  ddTai(d);
  dvmTai(b, d);
  dcxTai(d);
  mcSoat(d).then(function (doi) { if (doi && S.draft === d && document.getElementById('s3next')) scrStep3(); }, function () { });
  document.getElementById('s3add').onclick = function () { go(scrStep2, true); };
  var s3t = document.getElementById('s3tpl');
  if (s3t) s3t.onclick = async function () {
    var nm = await promptSheet('Tên mẫu đơn hàng', 'VD: Đơn NVL hàng tuần - Bếp Baker');
    if (!nm) return;
    var noiDung = JSON.stringify(d.items.map(function (it) {
      return { item_code: it.item_code, qty: it.qty, uom: it.uom, note: it.note || '', time: it.time };
    }));
    busy(1);
    try {
      /* trung ten voi mau cu cung loai phieu thi hoi ghi de, do la cach SUA noi dung mau */
      var cu = await getList('VGB Order Template', { fields: ['name'], filters: { template_name: nm, request_type: d.type }, limit_page_length: 1 });
      if (cu.length) {
        busy(0);
        var ghiDe = await confirmSheet('Đã có mẫu tên "' + nm + '"', 'Ghi đè mẫu cũ bằng danh sách món hiện tại? Mẫu dùng chung cả tiệm.', 'Ghi đè mẫu cũ');
        if (!ghiDe) return;
        busy(1);
        await api('frappe.client.set_value', { doctype: 'VGB Order Template', name: cu[0].name, fieldname: { items_json: noiDung, bo_phan: shortDep(d.bo_phan) || '' } });
        toast('Đã cập nhật mẫu "' + nm + '"', 3200);
      } else {
        await api('frappe.client.insert', {
          doc: {
            doctype: 'VGB Order Template', template_name: nm, request_type: d.type,
            bo_phan: shortDep(d.bo_phan) || undefined, dung_chung: 1,
            items_json: noiDung
          }
        });
        toast('Đã lưu mẫu "' + nm + '"', 3200);
      }
    } catch (err) { toast(errMsg(err), 4200); } finally { busy(0); }
  };
  document.getElementById('s3next').onclick = async function () {
    if (await mcDung(d)) return scrStep3();
    if (d.items.some(function (it) { return !(it.qty > 0); })) return toast('Có món chưa nhập số lượng');
    if (!await dvmHoi(d) || !await dcxHoi(d)) return;
    go(scrStep4);
  };
}
/* ---------- v930 Món đã đặt nhà cung cấp mà chưa về (anh Việt họp Kho 21/12/2026) ----------
   Bộ phận xin mua món Thu mua đã đặt rồi mà nhà cung cấp chưa giao thì thấy ngay trên
   thẻ món, kèm nút Nhắc Thu mua, thay vì xin thêm một phiếu nữa. Máy chủ:
   vagabond/don_mua_cho.py (mon_da_dat, nhac_thu_mua). Không có giá. Tiền tố dd = đã đặt. */

/* THUẦN: khối trên thẻ món. d.daDat[mã] là danh sách đơn đang chờ giao của món. */
/* Bộ nhớ món đã đặt theo TỪNG đối tượng phiếu, để ngoài S.draft: bản nháp lưu và mở lại
   (48-ban-soan-do.js) không mang theo số cũ, mở lại là đọc lại máy chủ (Codex #912). */
var DD_NHO = typeof WeakMap === 'function' ? new WeakMap() : null;
function ddNho(d) {
  if (!DD_NHO) return d.__dd || (d.__dd = { dat: {}, doc: {}, cho: {} });
  var x = DD_NHO.get(d);
  if (!x) { x = { dat: {}, doc: {}, cho: {} }; DD_NHO.set(d, x); }
  return x;
}

/* v1172: món kho này đang chờ giao ở phiếu xin chuyển khác. Chỉ nhắc, vẫn xin thêm được. */
async function dcxTai(d) {
  if (d.type !== 'Material Transfer' || !d.items.length || !d.set_warehouse) return;
  var n = ddNho(d), khoa = [d.set_warehouse, d.set_from_warehouse].concat(d.items.map(function (it) { return it.item_code; })).join('|');
  if (n.khoaXin === khoa) return;
  n.khoaXin = khoa;
  var r;
  try { r = await api('vagabond.phieu_xin.dang_cho', { kho_nhan: d.set_warehouse, kho_xuat: d.set_from_warehouse || '', ma_hang: JSON.stringify(d.items.map(function (it) { return it.item_code; })) }); }
  catch (e) { n.khoaXin = ''; return; }
  if (S.draft !== d || n.khoaXin !== khoa) return;
  n.xin = r.cho || {}; n.moc = r.moc || {};
  d.items.forEach(function (it, i) {
    var o = document.querySelector('[data-dcxo="' + i + '"]'), v = document.querySelector('[data-dvm="' + i + '"]');
    if (o) o.innerHTML = dcxKhoi(d, it, i);
    if (v) v.innerHTML = dvmKhoi(d, it, i);
  });
}
function dcxCho(d, it) { return (d.type === 'Material Transfer' && (ddNho(d).xin || {})[it.item_code]) || []; }
function dcxKhoi(d, it, i) {
  var ds = dcxCho(d, it);
  if (!ds.length) return '';
  return '<div class="tw"><div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00">' +
    '<b>Kho này đã xin món này, đang chờ giao.</b>' +
    ds.slice(-3).map(function (x) { return '<div style="margin-top:4px;overflow-wrap:anywhere">' + h(x.phieu) + ' ngày ' + h(dmy(x.lap)) + ': còn ' + num(x.con) + ' ' + h(x.dvt) + ' từ ' + h(shortWh(x.kho_xuat)) + (x.nguoi ? ', ' + h(x.nguoi) + ' xin' : '') + '</div>'; }).join('') +
    (ds.length > 3 ? '<div style="margin-top:4px">và ' + (ds.length - 3) + ' phiếu nữa</div>' : '') +
    '<button type="button" class="btn gh" data-x="' + i + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Bỏ món này, chờ phiếu cũ</button></div></div>';
}
/* Trước khi sang bước sau: bỏ các món đang chờ, hay vẫn xin thêm. Trả false là ở lại màn. */
async function dcxHoi(d) {
  var ds = d.items.filter(function (it) { return dcxCho(d, it).length; });
  if (!ds.length) return true;
  var k = await hoiChon(ds.length + ' món đang có phiếu xin chờ giao', ds.slice(0, 4).map(function (it) { return h(it.item_name); }).join(', ') + (ds.length > 4 ? ' và ' + (ds.length - 4) + ' món nữa' : '') + '.', [
    { k: 'bo', nhan: 'Bỏ các món đã xin', mo_ta: 'Kho giao theo phiếu cũ, không giao hai lần' },
    { k: 'them', nhan: 'Vẫn xin thêm', mo_ta: 'Khi số đang chờ không đủ dùng' }]);
  if (!k) return false;
  if (k === 'bo') {
    d.items = d.items.filter(function (it) { return ds.indexOf(it) < 0; });
    if (!d.items.length) { scrStep3(); toast('Mọi món đều đang có phiếu chờ giao, không cần gửi phiếu mới.', 5000); return false; }
  }
  return true;
}

function ddKhoi(d, it) {
  if (d.type !== 'Purchase') return '';
  var ds = ddNho(d).dat[it.item_code] || [], cho = ddChoMua(d, it);
  if (!ds.length) return cho;
  var tre = ds.some(function (x) { return x.qua_hen; });
  return cho + '<div class="tw"><div style="background:' + (tre ? '#fff1f0;border:1.5px solid #fecdca' : '#fff6e5;border:1.5px solid #fde3a7') +
    ';border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:' + (tre ? '#7a271a' : '#8a5b00') + '">' +
    '<b>Món này Thu mua đã đặt, đang chờ nhà cung cấp giao.</b>' +
    ds.slice(0, 3).map(function (x) { return '<div style="margin-top:4px">' + h(x.cau) + '</div>'; }).join('') +
    (ds.length > 3 ? '<div style="margin-top:4px">và ' + (ds.length - 3) + ' đơn nữa</div>' : '') +
    '<div style="margin-top:4px">' + (tre ? 'Trễ hẹn rồi: bấm Nhắc Thu mua để hỏi nhà cung cấp, đừng xin thêm kẻo về dư.' : 'Chỉ xin thêm nếu số đang chờ không đủ dùng.') + '</div>' +
    '<button type="button" class="btn gh" data-ddnhac="' + h(it.item_code) + '" style="margin:8px 0 0;min-height:44px;font-size:13px">🔔 Nhắc Thu mua</button>' +
    '</div></div>';
}

/* v1148 (anh Việt chọn 28/12/2026): món đã có phiếu xin khác về cùng kho mà Thu mua chưa mua. Chỉ nhắc. */
function ddChoMua(d, it) {
  var ds = (ddNho(d).cho[it.item_code] || []).filter(function (x) { return x.kho && x.kho === d.set_warehouse; });
  if (!ds.length) return '';
  return '<div class="tw"><div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00">' +
    '<b>Món này đã có người xin về kho này, Thu mua chưa mua.</b>' +
    ds.slice(-3).map(function (x) { return '<div style="margin-top:4px;word-break:break-word">' + h([x.nguoi, x.bo_phan].filter(Boolean).join(', ') || x.phieu) + ' xin ' + kl(x.sl, x.dvt) + (x.tao ? ', ngày ' + h(dmy(x.tao)) : '') + '</div>'; }).join('') +
    (ds.length > 3 ? '<div style="margin-top:4px">và ' + (ds.length - 3) + ' phiếu nữa</div>' : '') +
    '<div style="margin-top:4px">Chỉ xin phần cần thêm. Xin lại nguyên số cũ thì hàng về gấp đôi.</div></div></div>';
}

/* Đọc món đã đặt cho các món chưa đọc, rồi vẽ lại một lần. Màn đã đổi thì thôi. */
async function ddTai(d) {
  if (d.type !== 'Purchase') return;
  var nho = ddNho(d);
  var can = d.items.map(function (it) { return it.item_code; }).filter(function (m) { return m && !nho.doc[m]; });
  if (!can.length) return;
  can.forEach(function (m) { nho.doc[m] = 1; });
  try {
    var r = await api('vagabond.don_mua_cho.mon_da_dat', { ma_hang: JSON.stringify(can) });
    var mon = (r && r.mon) || {}, choMua = (r && r.cho_mua) || {}, doi = 0;
    /* Món vừa đọc mà không còn đơn chờ thì bỏ dòng cũ, không giữ cảnh báo đã hết hạn. */
    can.forEach(function (m) {
      if ((mon[m] || []).length) { nho.dat[m] = mon[m]; doi = 1; }
      else if (nho.dat[m]) { delete nho.dat[m]; doi = 1; }
      if ((choMua[m] || []).length) { nho.cho[m] = choMua[m]; doi = 1; }
      else if (nho.cho[m]) { delete nho.cho[m]; doi = 1; }
    });
    if (doi && S.draft === d && document.getElementById('s3next')) scrStep3();
  } catch (e) { can.forEach(function (m) { delete nho.doc[m]; }); }
}

async function ddNhac(nut) {
  busy(1);
  try {
    var r = await api('vagabond.don_mua_cho.nhac_thu_mua', { ma_hang: nut.getAttribute('data-ddnhac') });
    toast(r.cau, 6000);
    if (r.ok) { nut.disabled = true; nut.textContent = '✓ Đã nhắc Thu mua'; }
  } catch (e) { toast(errMsg(e), 6000); } finally { busy(0); }
}

function syncChips(b, i, v) {
  b.querySelectorAll('[data-tc^="' + i + '_"]').forEach(function (s) { s.classList.toggle('on', s.dataset.tc === i + '_' + v); });
}

/* ---------- 10. Buoc 4: xem lai va luu ---------- */
function scrStep4() {
  var d = S.draft, T = d.T;
  var times = {};
  d.items.forEach(function (it) { var k = hm(it.time); times[k] = (times[k] || 0) + 1; });
  var tSum = Object.keys(times).sort().map(function (t) { return t + ' (' + times[t] + ')'; }).join(', ');
  var lines = d.items.map(function (it, i) {
    return '<div class="kv"><span style="flex:1;color:#16181d;text-align:left">' + (i + 1) + '. ' + h(it.item_name) + '</span>' +
      '<b style="flex:0 0 auto">' + num(it.qty) + ' ' + h(it.uom) + (T.hasTime ? ' &middot; ' + h(hm(it.time)) : '') + '</b></div>';
  }).join('');
  var photos = d.photos.map(function (p, i) { return '<img src="' + p.url + '" data-rm="' + i + '">'; }).join('');
  var html = '<div class="card">' +
    '<div class="kv"><span>Loại phiếu</span><b>' + h(T.title) + '</b></div>' +
    (mrChup(d) ? '<div class="kv"><span>Làm bánh để</span><b>Chụp hình, không bán</b></div>' : '') +
    (d.set_from_warehouse ? '<div class="kv"><span>Kho xuất</span><b>' + h(shortWh(d.set_from_warehouse)) + '</b></div>' : '') +
    (mrChup(d) ? '<div class="kv"><span>Bếp làm</span><b>' + h(d.bep_nhan) + '</b></div>' : '<div class="kv"><span>Kho nhận</span><b>' + h(shortWh(d.set_warehouse)) + '</b></div>') +
    '<div class="kv"><span>Ngày cần</span><b>' + dmy(d.schedule_date) + '</b></div>' +
    (T.hasTime ? '<div class="kv"><span>' + h(T.timeLabel) + '</span><b>' + h(tSum) + '</b></div>' : '') +
    '<div class="kv"><span>Bộ phận yêu cầu</span><b>' + h(shortDep(d.bo_phan)) + '</b></div>' +
    '<div class="kv"><span>Người yêu cầu</span><b>' + h(d.nguoi_yeu_cau) + '</b></div>' +
    '</div>' +
    '<div class="sec">' + d.items.length + ' hàng hoá</div><div class="card">' + lines + '</div>' +
    '<div class="sec">Ghi chú chung</div><div class="card"><div style="padding:12px 14px">' +
    '<textarea class="nt" id="s4note" rows="3" placeholder="Ghi chú cho cả phiếu...">' + h(d.note) + '</textarea></div>' +
    '<div class="att">' + photos + '<div class="ph" id="s4cam"><div style="font-size:22px">📷</div>Thêm ảnh</div></div></div>' +
    '<input type="file" accept="image/*" id="s4file" style="display:none">';
  var b = frame('Xem lại phiếu', html, {
    footer: '<div class="row2"><button class="btn gh" id="s4save">Lưu nháp</button><button class="btn" id="s4send">Lưu và gửi</button></div>'
  });
  var fi = document.getElementById('s4file');
  document.getElementById('s4cam').onclick = function () { fi.click(); };
  fi.onchange = function () { if (fi.files[0]) addPhoto(fi.files[0]); };
  b.onclick = function (e) {
    var r = e.target.closest('[data-rm]');
    if (r) { d.photos.splice(+r.dataset.rm, 1); scrStep4(); }
  };
  document.getElementById('s4save').onclick = function () { d.note = document.getElementById('s4note').value; saveDraft(0); };
  document.getElementById('s4send').onclick = function () { d.note = document.getElementById('s4note').value; saveDraft(1); };
}

function addPhoto(file) {
  var fr = new FileReader();
  fr.onload = function () {
    var img = new Image();
    img.onload = function () {
      var mx = 1280, w = img.width, ht = img.height;
      if (w > mx || ht > mx) { var s = mx / Math.max(w, ht); w = Math.round(w * s); ht = Math.round(ht * s); }
      var cv = document.createElement('canvas'); cv.width = w; cv.height = ht;
      cv.getContext('2d').drawImage(img, 0, 0, w, ht);
      var url = cv.toDataURL('image/jpeg', 0.72);
      S.draft.photos.push({ url: url, b64: url.split(',')[1], name: 'anh-' + (S.draft.photos.length + 1) + '.jpg' });
      scrStep4();
    };
    img.src = fr.result;
  };
  fr.readAsDataURL(file);
}

/* THUẦN (v964): {món: [đơn]} của gợi ý thành {đơn: [món]} chỉ với món còn trong phiếu. */
function donDatCuaPhieu(donDat, items, donBu) {
  var ra = {}, bu = {}, coBu = 0;
  (items || []).forEach(function (it) {
    if ((donBu || {})[it.item_code] > 0 && ((donDat || {})[it.item_code] || []).length) { bu[it.item_code] = donBu[it.item_code]; coBu = 1; }
    ((donDat || {})[it.item_code] || []).forEach(function (so) {
      ra[so] = ra[so] || [];
      if (ra[so].indexOf(it.item_code) < 0) ra[so].push(it.item_code);
    });
  });
  if (coBu) ra._bu = bu;
  return Object.keys(ra).length ? JSON.stringify(ra) : '';
}
/* v1035 (anh Việt 24/12/2026): xin mua món Kho tổng đang còn đủ thì thành phiếu xin chuyển kho.
   THUẦN: các món của phiếu mua mà tồn Kho tổng (theo đơn vị kho) đủ cho số xin. */
function monKhoDu(d, ton) {
  if (d.type !== 'Purchase' || d.set_warehouse !== KHO_TONG) return [];
  return (d.items || []).filter(function (it) { return it.qty > 0 && (Number(ton[it.item_code]) || 0) + 0.0001 >= it.qty * (it.cf || 1); });
}
/* THUẦN: món của phiếu mua thành dòng xin chuyển. Mã chung mà hàng còn nằm ở mã theo hãng thì lấy
   đúng mã đang có hàng: ưu tiên một mã đủ cả số xin, không thì từ mã nhiều nhất trở xuống. */
function dongChuyen(du, ton) {
  var ra = [];
  du.forEach(function (it) {
    var can = it.qty * (it.cf || 1), o = (ton._ma || {})[it.item_code];
    if (!o || o[it.item_code] + 0.0001 >= can) return ra.push({ item_code: it.item_code, qty: it.qty, uom: it.uom, stock_uom: it.stock_uom, conversion_factor: it.cf || 1, note: it.note });
    var ma = Object.keys(o).sort(function (a, b) { return o[b] - o[a]; });
    ma.forEach(function (m) {
      var lay = Math.min(o[m], can);
      if (lay <= 0.0001) return;
      can = Math.round((can - lay) * 1e6) / 1e6;
      ra.push({ item_code: m, qty: lay, uom: it.stock_uom, stock_uom: it.stock_uom, conversion_factor: 1, note: it.note });
    });
  });
  return ra;
}
/* Hỏi một lần trước khi gửi, theo tồn vừa đọc lại. Trả null là thôi; {} là vẫn mua hết;
   {kho, du, dong} là chuyển các món `du` về `kho`. */
async function hoiChuyenKho(d) {
  if (d.type !== 'Purchase' || d.set_warehouse !== KHO_TONG || laKhoCuaToi(KHO_TONG)) return {};
  var ton;
  busy(1);
  try { ton = await tonKhoTong(d.type); } catch (e) { return {}; } finally { busy(0); }
  var du = monKhoDu(d, ton);
  if (!du.length) return {};
  var khoa = 'vgb_kho_nhan_' + S.user + '_' + (d.bo_phan || ''), nho = '', cua = khoGiuCuaToi();
  try { nho = localStorage.getItem(khoa) || ''; } catch (e) { }
  if (S.wh.indexOf(nho) < 0) nho = cua.length === 1 ? cua[0] : '';
  var ds = du.slice(0, 4).map(function (it) { return h(it.item_name); }).join(', ') + (du.length > 4 ? ' và ' + (du.length - 4) + ' món nữa' : '');
  var chon = [];
  if (nho) chon.push({ k: nho, nhan: 'Chuyển về ' + shortWh(nho), mo_ta: 'Kho tổng giao ' + du.length + ' món, không phải chờ mua' });
  chon.push({ k: '__kho', nhan: nho ? 'Chuyển về kho khác' : 'Lấy từ Kho tổng, chọn kho nhận', mo_ta: 'Kho tổng giao ' + du.length + ' món, không phải chờ mua' });
  chon.push({ k: '__mua', nhan: 'Vẫn xin mua', mo_ta: 'Khi cần nhiều hơn số Kho tổng đang có' });
  var k = await hoiChon('Kho tổng còn đủ ' + du.length + ' món', ds + '.', chon);
  if (k === '__mua') return {};
  if (k === '__kho') k = await hoiChon('Kho nhận hàng', '', S.wh.filter(function (w) { return w !== KHO_TONG; }).map(function (w) { return { k: w, nhan: shortWh(w) }; }));
  if (!k) return null;
  try { localStorage.setItem(khoa, k); } catch (e) { }
  return { kho: k, du: du, dong: dongChuyen(du, ton) };
}

/* Ghi chú chung và ảnh của phiếu đang soạn, gắn vào phiếu vừa lưu. */
async function ghiKem(d, ten) {
  if (d.note) {
    try { await api('frappe.desk.form.utils.add_comment', { reference_doctype: 'Material Request', reference_name: ten, content: d.note, comment_email: S.user, comment_by: S.user }); } catch (e) { }
  }
  for (var i = 0; i < d.photos.length; i++) {
    try {
      await api('frappe.client.insert', {
        doc: {
          doctype: 'File', file_name: ten + '-' + d.photos[i].name, is_private: 0,
          attached_to_doctype: 'Material Request', attached_to_name: ten,
          content: d.photos[i].b64, decode: 1
        }
      });
    } catch (e) { }
  }
}
/* v1229 (Panettone đếm sai nên xin làm gấp rồi thừa): bánh mùa mà số đếm đã cũ, đang lệch hay đang dự kiến thừa thì nhắc
   trước khi gửi bếp. Chỉ nhắc, vẫn gửi được. Không đọc được thì thôi, không giữ phiếu lại. */
async function muaHoi(d) {
  var r;
  if (d.type !== 'Manufacture' || mrChup(d)) return true;
  try { r = await api('vagabond.mua_vu_dem.nhac_xin', { ma: JSON.stringify(d.items.map(function (it) { return it.item_code; })) }); } catch (e) { return true; }
  if (!r || !(r.ds || []).length) return true;
  var k = await hoiChon('Đếm lại trước khi xin làm?', r.ds.slice(0, 4).map(function (x) { return h(x); }).join('<br>') + (r.ds.length > 4 ? '<br>và ' + (r.ds.length - 4) + ' món nữa' : ''), [
    { k: 'dem', nhan: 'Đếm lại trước', mo_ta: 'Lưu nháp phiếu này, mở tấm Đếm bánh' },
    { k: 'gui', nhan: 'Vẫn gửi bếp', mo_ta: 'Đã chắc số bánh trong tủ' }]);
  return k === 'gui' ? true : k;
}

async function saveDraft(submitIt) {
  var d = S.draft, T = d.T, chuyen = {}, phieuCk = null;
  if (await mcDung(d)) return go(scrStep3);
  if (submitIt) {
    var hoiMua = await muaHoi(d);
    if (hoiMua === 'dem') { sdLuuNgay(); location.href = '/kiem-banh?diem=SALES&dem=1'; return; }
    if (!hoiMua) return;
  }
  if (submitIt) { chuyen = await hoiChuyenKho(d); if (!chuyen) return; }
  busy(1);
  try {
    if (chuyen.kho) {
      phieuCk = await api('frappe.client.insert', { doc: {
        doctype: 'Material Request', naming_series: 'MAT-MR-.YYYY.-', company: COMPANY, material_request_type: 'Material Transfer',
        transaction_date: today(), schedule_date: d.schedule_date, set_from_warehouse: KHO_TONG, set_warehouse: chuyen.kho,
        bo_phan_yeu_cau: shortDep(d.bo_phan) || undefined, nguoi_yeu_cau: d.nguoi_yeu_cau || undefined,
        items: chuyen.dong.map(function (x) {
          return { doctype: 'Material Request Item', item_code: x.item_code, qty: x.qty, uom: x.uom, stock_uom: x.stock_uom, conversion_factor: x.conversion_factor,
            schedule_date: d.schedule_date, from_warehouse: KHO_TONG, warehouse: chuyen.kho, description: x.note || undefined };
        })
      } });
      await ghiKem(d, phieuCk.name);
      await api('frappe.client.submit', { doc: await api('frappe.client.get', { doctype: 'Material Request', name: phieuCk.name }) });
      /* Phiếu chuyển đã gửi: bỏ khỏi phiếu mua ngay, phần mua hỏng mà bấm lại thì không gửi chuyển hai lần. */
      d.items = d.items.filter(function (it) { return chuyen.du.indexOf(it) < 0; });
      /* Bản soạn dở trên máy theo kịp ngay: còn phần mua thì giữ phần đó, hết thì xong nháp (Codex #997). */
      if (d.items.length) sdLuuNgay(); else if (SD.dk) sdDaLuu(SD.dk);
      if (!d.items.length) {
        busy(0); toast('Đã gửi phiếu xin chuyển kho ' + phieuCk.name + ' cho Kho tổng, không phải mua', 5000);
        S.draft = null; reset(scrHome);
        return go(function () { return scrMRList(typeOf('Material Transfer')); });
      }
    }
    var doc = {
      doctype: 'Material Request', naming_series: 'MAT-MR-.YYYY.-', company: COMPANY,
      material_request_type: T.key, transaction_date: today(), schedule_date: d.schedule_date,
      set_warehouse: d.set_warehouse || undefined,
      set_from_warehouse: d.set_from_warehouse || undefined,
      bo_phan_yeu_cau: shortDep(d.bo_phan) || undefined,
      nguoi_yeu_cau: d.nguoi_yeu_cau || undefined,
      custom_bep_nhan: (T.key === 'Manufacture' ? d.bep_nhan : '') || undefined,
      vgb_muc_dich: mrChup(d) ? MR_CHUP : undefined,
      vgb_don_dat: (T.key === 'Manufacture' ? donDatCuaPhieu(d.donDat, d.items, d.donBu) : '') || undefined,
      items: d.items.map(function (it) {
        return {
          doctype: 'Material Request Item', item_code: it.item_code, item_name: it.item_name,
          qty: it.qty, uom: it.uom, stock_uom: it.stock_uom, conversion_factor: it.cf || 1,
          schedule_date: d.schedule_date,
          gio_can_lay: T.hasTime ? (hm(it.time) + ':00') : undefined,
          warehouse: d.set_warehouse || undefined,
          from_warehouse: d.set_from_warehouse || undefined,
          description: (it.note ? it.item_name + ' - ' + it.note : it.item_name)
        };
      })
    };
    var saved = await api('frappe.client.insert', { doc: doc });
    await ghiKem(d, saved.name);
    if (submitIt) {
      var full = await api('frappe.client.get', { doctype: 'Material Request', name: saved.name });
      await api('frappe.client.submit', { doc: full });
    }
    busy(0);
    toast('Đã lưu phiếu ' + saved.name + (phieuCk ? ' và phiếu xin chuyển kho ' + phieuCk.name : ''), phieuCk ? 5000 : 3200);
    S.draft = null;
    reset(scrHome);
    go(function () { return scrMRList(T); });
  } catch (err) { busy(0); toast(errMsg(err), 4200); }
}

/* ---------- 11. Duyet phieu chi ---------- */
var PAYFLOW = [
  { state: 'Nháp', action: 'Gửi kiểm tra', next: 'Chờ FIN kiểm tra', role: 'AP Officer', ok: 1 },
  { state: 'Chờ FIN kiểm tra', action: 'Xác nhận hợp lệ', next: 'Chờ giám đốc duyệt', role: 'AP Kiểm soát (FIN)', ok: 1 },
  { state: 'Chờ FIN kiểm tra', action: 'Trả lại', next: 'Bị trả lại', role: 'AP Kiểm soát (FIN)', ok: 0 },
  /* Giam doc ky thi phieu sang buoc CHO CHUYEN TIEN, khong ghi so.
     Anh Viet 03/09/2026: *"giam doc duyet la moi duyet chi thoi, ke toan
     chi tien roi dinh kem UNC, khop giao dich SePay vao thi moi ghi so"*. */
  { state: 'Chờ giám đốc duyệt', action: 'Duyệt chi', next: 'Đã duyệt chi - chờ chuyển tiền', role: 'AP Giám đốc', ok: 1 },
  { state: 'Chờ giám đốc duyệt', action: 'Trả lại', next: 'Bị trả lại', role: 'AP Giám đốc', ok: 0 },
  /* Buoc nay KHONG di qua apply_workflow: no phai qua cua rieng de soat uy
     nhiem chi va giao dich ngan hang truoc khi ghi so. Xem pvXacNhan. */
  { state: 'Đã duyệt chi - chờ chuyển tiền', action: 'Xác nhận đã chuyển tiền', next: 'Đã duyệt - Đã ghi sổ', role: 'AP Kiểm soát (FIN)', ok: 1, cua_rieng: 1 },
  { state: 'Đã duyệt chi - chờ chuyển tiền', action: 'Trả lại', next: 'Bị trả lại', role: 'AP Kiểm soát (FIN)', ok: 0 },
  { state: 'Bị trả lại', action: 'Gửi kiểm tra', next: 'Chờ FIN kiểm tra', role: 'AP Officer', ok: 1 }
];

/* Nhan doc tren man. O trang thai giu ten cu de phieu cu khong mo coi, con
   chu hien ra thi noi dung nghia moi. */
var PAYNHAN = {
  'Nháp': 'Nháp',
  'Chờ FIN kiểm tra': 'Chờ kế toán kiểm tra',
  'Chờ giám đốc duyệt': 'Chờ giám đốc duyệt chi',
  'Đã duyệt chi - chờ chuyển tiền': 'Đã duyệt chi, chờ chuyển tiền',
  'Đã duyệt - Đã ghi sổ': 'Đã chuyển tiền, đã ghi sổ',
  'Bị trả lại': 'Bị trả lại'
};
function payNhan(s) { return PAYNHAN[s] || s || ''; }
function myPayStates() {
  var s = [];
  PAYFLOW.forEach(function (t) { if (hasRole(t.role) && s.indexOf(t.state) < 0) s.push(t.state); });
  return s.length ? s : ['__none__'];
}
function myPayRoleLabel() {
  if (hasRole('AP Giám đốc')) return 'Giám đốc duyệt chi';
  if (hasRole('AP Kiểm soát (FIN)')) return 'Kiểm soát tài chính';
  return 'Lập và gửi phiếu chi';
}
var payTab = '';
async function scrPayList() {
  frame('Duyệt phiếu chi', '<div class="emp"><div class="e1">⏳</div></div>');
  var mine = myPayStates();
  /* CHI phieu CHI, tuc payment_type = "Pay".

     Anh Viet 22/08/2026: *"sao tu nhien lai co ca HDM cua khach le online
     the nhi"*. Vi sao lot vao: luong duyet dat tren CA doctype Payment
     Entry, nen Frappe gan trang thai "Nhap" cho MOI phieu tien moi, ke ca
     phieu THU tien khach do may tu tao khi doi soat sao ke. O `custom_loai_chi`
     khong phan biet duoc vi no co gia tri mac dinh, phieu thu cung mang
     "Thanh toan cong no NCC".

     Loc theo `payment_type` la cach chac nhat: phieu thu tien khach khong
     phai phieu chi, khong bao gio duoc xuat hien o man nay. */
  var docs = await getList('Payment Entry', {
    fields: ['name', 'posting_date', 'party_name', 'party', 'party_type', 'paid_amount', 'workflow_state', 'mode_of_payment', 'custom_loai_chi', 'remarks', 'owner'],
    filters: { payment_type: 'Pay', workflow_state: ['in', mine] }, limit_page_length: 60, order_by: 'posting_date desc, name desc'
  });
  /* LOC THEM MOT TANG: phieu tra tien cho KHACH khong thuoc man nay.

     Loc `payment_type = "Pay"` o tren da duoi duoc phieu THU tien khach ra,
     nhung con mot loai nua lot qua: phieu HOAN tien cho khach. No cung la
     tien di ra nen cung mang "Pay", chi khac o cho ben nhan la Customer chu
     khong phai Supplier. Ngay 03/09/2026 tab "Nháp" dang giu hai to nhu vay,
     APP-26-08-413 va APP-26-08-388, ca hai deu neo vao hoa don ban.

     Chung khong bien mat: luong hoan tien khach co man rieng. O day chi go
     chung ra khoi hang doi duyet chi cho nha cung cap, va noi ro con bao
     nhieu to nam nham cho de con biet duong di don.
     Loc tren may chu khong loc o may chu: `party_type != Customer` trong SQL
     se an luon nhung phieu bo trong o do, ma phieu chi noi bo thi hay bo
     trong that. */
  var lac = docs.filter(function (d) { return (d.party_type || '') === 'Customer'; });
  docs = docs.filter(function (d) { return (d.party_type || '') !== 'Customer'; });
  var done = await getList('Payment Entry', {
    fields: ['name', 'posting_date', 'party_name', 'paid_amount', 'workflow_state'],
    filters: { payment_type: 'Pay', workflow_state: ['in', ['Đã duyệt - Đã ghi sổ', 'Bị trả lại']] }, limit_page_length: 25, order_by: 'modified desc'
  });
  /* TAB "TÔI LẬP": phieu cua chinh minh, dang o bat ky buoc nao.

     Man nay chia tab theo VAI: moi tab la mot buoc, va chi ai co vai xu ly
     buoc do moi thay tab do. Rat gon cho nguoi duyet, nhung nguoi LAP thi
     mat dau phieu ngay sau khi gui: AP Officer chi co hai tab "Nháp" va
     "Bị trả lại", nen phieu vua chuyen sang "Chờ FIN kiểm tra" la bien khoi
     man hinh cua ho, khong con cho nao trong app xem lai duoc.

     Uyen 03/09/2026 bao dung canh nay voi phieu tra truoc: lap xong thi ben
     app khong hien len, tren desktop thi co. Chip "Trả trước NCC" ben man Ho
     so thanh toan lo cho phieu tra truoc; tab nay lo cho moi phieu chi khac.

     Tab chi bay ra khi nguoi do THAT SU co phieu dang treo. */
  var cuaToi = [];
  try {
    cuaToi = await getList('Payment Entry', {
      fields: ['name', 'posting_date', 'party_name', 'party', 'party_type', 'paid_amount', 'workflow_state', 'custom_loai_chi'],
      filters: { payment_type: 'Pay', owner: S.user, docstatus: 0 }, limit_page_length: 40, order_by: 'creation desc'
    });
    cuaToi = cuaToi.filter(function (d) { return (d.party_type || '') !== 'Customer'; });
  } catch (e) { cuaToi = []; }
  var TAB_TOI = '📄 Tôi lập';
  if (!payTab) payTab = mine[0] || 'Xong';
  function draw() {
    var tabs = mine.concat(cuaToi.length ? [TAB_TOI] : []).concat(['Đã xử lý']);
    if (tabs.indexOf(payTab) < 0) payTab = tabs[0];
    var chips = tabs.map(function (s) {
      var c = s === 'Đã xử lý' ? done.length
        : (s === TAB_TOI ? cuaToi.length : docs.filter(function (d) { return d.workflow_state === s; }).length);
      return '<div class="chip' + (payTab === s ? ' on' : '') + '" data-s="' + h(s) + '">' + h(s) + ' ' + c + '</div>';
    }).join('');
    var rows = payTab === 'Đã xử lý' ? done
      : (payTab === TAB_TOI ? cuaToi : docs.filter(function (d) { return d.workflow_state === payTab; }));
    var lst = rows.length ? '<div class="lst">' + rows.map(function (d) {
      var cls = d.workflow_state === 'Đã duyệt - Đã ghi sổ' ? 'g' : (d.workflow_state === 'Bị trả lại' ? 'r' : (d.workflow_state === 'Nháp' ? 'w' : 'b'));
      return '<div class="li" data-n="' + h(d.name) + '"><div class="lt">' +
        '<div class="l1">' + h(d.party_name || d.party || d.name) + '</div>' +
        '<div class="l2">' + h(d.name) + ' &middot; ' + dmy(d.posting_date) + (d.custom_loai_chi ? '<br>' + h(d.custom_loai_chi) : '') + '</div></div>' +
        '<div style="text-align:right"><div class="amt">' + money(d.paid_amount) + '</div>' +
        '<span class="st ' + cls + '" style="margin-top:4px">' + h(d.workflow_state) + '</span></div></div>';
    }).join('') + '</div>' : payRong();
    /* Nhac ho so thanh toan NGAY TREN danh sach, khong doi den luc trong.
       Ban cu chi noi khi tab dang mo khong con to nao. Nguoi nao tab con
       mot to le thi khong bao gio thay dong nay, ma ben kia van dang co
       tam bo cho ho. */
    var nhac = (paySoHoSo && rows.length)
      ? '<div class="card" style="padding:10px 12px;background:#fff7ed;border:1.5px solid #fed7aa;font-size:12.5px;color:#9a3412;line-height:1.55">' +
        '🏦 Còn <b>' + paySoHoSo + '</b> hồ sơ thanh toán đang chờ bạn xử lý' +
        (paySoTre ? ', <b>' + paySoTre + '</b> đã quá hạn' : '') + '. ' +
        '<button class="btn gh" data-hstt="1" style="margin:8px 0 0;padding:7px 10px;font-size:12.5px">Mở Hồ sơ thanh toán</button></div>'
      : '';
    var nhacLac = lac.length
      ? '<div class="card" style="padding:10px 12px;background:#f8fafc;border:1px solid #e2e8f0;font-size:12px;color:#64748b;line-height:1.55">' +
        'Có ' + lac.length + ' phiếu hoàn tiền cho khách đang nằm nhầm trong hàng đợi duyệt chi nhà cung cấp. ' +
        'Chúng được ẩn khỏi màn này, xử lý ở màn Hoàn tiền.</div>'
      : '';
    var b = frame('Duyệt phiếu chi', locGonThe([{ ten: 'Trạng thái', html: '<div class="chips">' + chips + '</div>' }]) + nhac + lst + nhacLac);
    b.onclick = function (e) {
      var c = e.target.closest('[data-s]'); if (c) { payTab = c.dataset.s; return draw(); }
      if (e.target.closest('[data-hstt]')) return vgbGo('APPTT');
      var r = e.target.closest('[data-n]'); if (r) go(function () { return scrPayView(r.dataset.n); });
    };
  }
  draw();
  payDoHoSo(draw);
}

/* So ho so thanh toan dang cho CHINH nguoi nay, doc mot lan moi lan mo man. */
var paySoHoSo = 0;

var paySoTre = 0;

async function payDoHoSo(ve) {
  paySoHoSo = 0; paySoTre = 0;
  try {
    var kq = await api('vagabond.viec_can_lam.danh_sach', { loai: 'ho_so_tt' });
    var ds = (kq && kq.ds) || [];
    /* DEM THEO BUOC, KHONG DEM THEO MAU.

       Ban cu dem `tt === 'cho_duyet'`. Ma o `tt` con mang mot nghia thu hai
       la mau bay tren man Viec can lam, va tre han an tren tat ca - ho so
       nao qua han la doi thanh 'tre_hen'. Ket qua: cang de lau cang bi dem
       sot, tuc la dung nguoc voi cai minh muon.

       Chi Dung 03/09/2026 mo man nay thay dau tich xanh "khong co phieu nao
       can xu ly", trong khi ben Ho so thanh toan dang co tam bo cho chi
       chuyen tien, vai bo qua han tu 12/08.

       Danh sach tra ve DA loc theo vai roi, moi dong deu la viec cua chinh
       nguoi nay. Nen dem tat ca, tru ban nhap cua nguoi khac. */
    var cua_toi = ds.filter(function (x) { return (x.buoc || x.tt) !== 'ban_nhap' && !+x.lo_chi; });
    paySoHoSo = cua_toi.length;
    paySoTre = cua_toi.filter(function (x) { return x.tt === 'tre_hen'; }).length;
  } catch (e) { return; }
  if (paySoHoSo && ve) ve();
}

/* O RONG cua man Duyet phieu chi.

   Anh Viet 27/08/2026: ke toan gui ba ho so thanh toan len cho giam doc
   duyet, anh mo man nay va thay trong tron, tuong he thong khong dong bo.

   That ra co HAI hang doi tien khac nhau. Man nay doc Payment Entry, tuc
   tung phieu chi le. Con ho so thanh toan APP la mot loai chung tu khac,
   gom nhieu hoa don cua mot nha cung cap vao mot bo, va no nam ben man Ho
   so thanh toan. Hai hang doi, ma chi mot cai mang ten "Duyet phieu chi".

   Nen o rong khong duoc noi trong khong. No phai noi ro hang doi kia con
   bao nhieu bo, va bay san duong sang do. */
function payRong() {
  if (paySoHoSo) {
    return '<div class="emp"><div class="e1">🏦</div>' +
      '<div class="e2">Không có phiếu chi lẻ nào ở bước này</div>' +
      '<div style="font-size:13px;color:#8a90a0;margin-top:10px;line-height:1.6;padding:0 18px">' +
      'Nhưng còn <b style="color:#c0392b">' + paySoHoSo + '</b> hồ sơ thanh toán đang chờ bạn xử lý' +
      (paySoTre ? ', trong đó <b style="color:#c0392b">' + paySoTre + '</b> hồ sơ đã quá hạn trả' : '') + '. ' +
      'Hồ sơ thanh toán gom nhiều hoá đơn của một nhà cung cấp vào một bộ, nằm ở màn riêng.</div>' +
      '<button class="btn" data-hstt="1" style="margin:14px 18px 0">Mở Hồ sơ thanh toán</button></div>';
  }
  return '<div class="emp"><div class="e1">✅</div><div class="e2">Không có phiếu nào cần xử lý</div></div>';
}

/* Tinh hinh chuyen tien cua phieu dang mo, de nut xac nhan biet dang thieu
   gi ma noi cho dung. */
var pvTh = null;

/* Ke toan xac nhan da chuyen tien. Di qua cua rieng chu khong qua duong
   workflow chung: cua nay soat uy nhiem chi va giao dich ngan hang truoc
   khi cho phieu ghi so. */
async function pvXacNhan(d, name) {
  var unc = tdkDs('pvunc') || [];
  var th = pvTh || {};
  if (!unc.length && !th.so_unc) {
    return baoTin('Đính tờ uỷ nhiệm chi vào phiếu trước đã. Đó là bằng chứng tiền đã rời tài khoản.',
      'Chưa có uỷ nhiệm chi');
  }
  var lyDo = null;
  if (!th.du_tien) {
    if (!th.duoc_bo_qua_sepay) {
      return baoTin('Chưa thấy giao dịch ngân hàng nào mang mã phiếu này. Chờ ngân hàng đẩy về rồi xác nhận lại. ' +
        'Nếu tiền đã đi thật thì nhờ kế toán trưởng xác nhận.', 'Chưa thấy tiền ra khỏi tài khoản');
    }
    lyDo = await promptSheet('Ngân hàng chưa báo giao dịch',
      'Tiền đã chuyển thật thì ghi một câu lý do, câu này nằm lại trên phiếu để kỳ sau đối chiếu.');
    if (lyDo === null) return;
    if (!lyDo) return toast('Phải ghi lý do thì mới ghi sổ sớm được');
  }
  /* v1026: tiền ra bằng dòng gộp của lô chi thì máy lấy đúng dòng đó, khỏi gõ. */
  var ma = th.lo_gop ? '' : await promptSheet('Mã giao dịch ngân hàng', 'Số tham chiếu trên uỷ nhiệm chi. Bỏ trống cũng được.');
  if (ma === null) return;
  if (!await confirmSheet('Xác nhận đã chuyển tiền?',
    'Phiếu ' + name + ' · ' + money(d.paid_amount) + ' đ cho ' + (d.party_name || d.party) +
    '.\n\nXác nhận xong là phiếu ghi sổ, tiền trừ khỏi sổ và công nợ nhà cung cấp giảm.',
    'Đã chuyển tiền')) return;
  busy(1);
  try {
    var kq = await api('vagabond.duyet_chi.xac_nhan_da_chuyen', {
      name: name, ma_giao_dich: ma || '', ly_do_som: lyDo || '',
      /* tdkDs trả thẳng mảng ĐƯỜNG DẪN (chuỗi), không phải đối tượng. Bản
         từ v414 lấy x.url nên gửi lên [null]: tệp đã tải lên mà máy chủ báo
         "Chưa đính uỷ nhiệm chi" (APP-26-09-799, 22/09/2026). */
      unc: JSON.stringify(unc.map(function (x) { return typeof x === 'string' ? x : (x && x.url) || ''; }))
    });
    busy(0);
    tdkNap('pvunc', []);
    var thu = (kq && kq.thu) || {};
    if (thu.vi_sao) baoTin('Đã ghi sổ phiếu ' + name + '.\n\nThư báo nhà cung cấp chưa gửi: ' + thu.vi_sao);
    else toast('Đã ghi sổ phiếu ' + name + (thu.gui ? ', thư báo nhà cung cấp đã xếp hàng gửi' : ''), 3200);
    back();
  } catch (err) { busy(0); toast(errMsg(err), 6000); }
}

/* ---------- v528: chi truoc, hoa don ve sau tren phieu tra truoc ----------
   Anh Viet 25/09/2026: phieu tra truoc NCC (APP-26-09-893) da ghi so thi man
   phieu chi "khong co thao tac". Them ba viec, moi viec di dung cua da co:
   khop sao ke (coc_app.noi_sao_ke_coc), dinh uy nhiem chi
   (duyet_chi.dinh_unc_sau), noi hoa don ve = can tru khoan tra truoc vao hoa
   don (coc_app.can_coc, anh Viet chot "can tru luon"). */
/* Phiếu trả trước nhà cung cấp: còn dòng đơn mua, dòng hoá đơn đã cấn mang
 * dấu đơn gốc, hoặc diễn giải "Trả trước ... cho đơn mua ..." (gỡ hoá đơn
 * trên Desk làm mất dòng đơn mua, chị Dung 16/12/2026). Máy chủ
 * (tra_truoc.neo_phieu) kiểm lại đơn mua có thật, đúng nhà cung cấp. */
function pvLaTraTruoc(d) {
  if (!d || d.payment_type !== 'Pay' || d.party_type !== 'Supplier') return false;
  if ((d.references || []).some(function (r) {
    return r.reference_doctype === 'Purchase Order' || r.advance_voucher_type === 'Purchase Order';
  })) return true;
  return /Trả trước [\d.,]+ đ cho đơn mua \S+ \(/.test(String(d.remarks || '').normalize('NFC').split(/\s+/).join(' '));
}

/* "a, b, c và 4 tờ nữa": danh sách dài không chiếm hết màn. `don` là chữ đếm, bỏ trống là "tờ". */
function pvRutGon(ds, n, don) {
  ds = ds || [];
  return ds.slice(0, n).join(', ') + (ds.length > n ? ' và ' + (ds.length - n) + ' ' + (don || 'tờ') + ' nữa' : '');
}

function pvKhoiTraTruoc(tt) {
  var html = '<div class="sec">Chi trước, hoá đơn về sau</div><div class="card" style="padding:13px 14px">';
  if (!tt || tt.loi) return html + '<div style="font-size:13px;color:#b3261e">' + h((tt && tt.loi) || '') + '</div></div>';
  if (!tt.la_tra_truoc) return '';
  var dong = function (xong, chu) { return '<div style="font-size:13.5px;line-height:1.7">' + (xong ? '✅' : '⬜') + ' ' + chu + '</div>'; };
  html += dong(!tt.can_noi_sao_ke, 'Sao kê ngân hàng: <b>' + (tt.sao_ke.length ? h(tt.sao_ke.join(', ')) : 'chưa khớp') + '</b>');
  html += dong(tt.so_unc > 0, 'Uỷ nhiệm chi: <b>' + (tt.so_unc ? tt.so_unc + ' tờ' : 'chưa có') + '</b>');
  /* Codex #370 F1: trên màn 390x844 danh sách dài không được đẩy ba nút
     xuống dưới màn đầu. Trên khối nút chỉ có số tờ và tổng tiền; danh sách
     đủ nằm dưới khối nút, mở theo yêu cầu. */
  var tongCan = tt.da_can.reduce(function (a, x) { return a + (Number(x.tien) || 0); }, 0);
  html += dong(tt.con_coc <= 0, 'Hoá đơn đã cấn: <b>' + (tt.da_can.length
    ? tt.da_can.length + ' tờ, ' + money(tongCan) + ' đ' : 'chưa có') + '</b>' +
    (tt.con_coc > 0 ? ' · còn trả trước chưa cấn <b>' + money(tt.con_coc) + ' đ</b>' : ''));
  html += '<div style="display:flex;flex-direction:column;gap:8px;margin-top:12px">';
  if (tt.can_noi_sao_ke) html += '<button class="btn gh" id="pvKhopSk" style="margin:0">🏦 Khớp sao kê thủ công</button>';
  if (tt.con_coc > 0) html += '<button class="btn" id="pvNoiHd" style="margin:0">🔗 Nối hoá đơn về sau (cấn trừ)</button>';
  html += '</div>';
  if ((tt.nhap || []).length) html += '<div style="font-size:12.5px;color:#92400e;margin-top:9px;line-height:1.55">Nhà cung cấp này còn ' + tt.nhap.length +
    ' hoá đơn chưa ghi sổ (' + h(pvRutGon(tt.nhap.map(function (x) { return x.bill_no || x.name; }), 3)) + '). Ghi sổ tờ đó trước rồi mới cấn được.</div>';
  if (tt.da_can.length) html += '<details style="margin-top:9px;font-size:13px"><summary style="min-height:44px;line-height:44px;cursor:pointer">Xem ' + tt.da_can.length + ' hoá đơn đã cấn</summary>' +
    tt.da_can.map(function (x) { return '<div style="padding:4px 0">' + h(x.hoa_don) + ' · ' + money(x.tien) + ' đ</div>'; }).join('') + '</details>';
  return html + '</div>';
}

function pvNoiTraTruoc(tt, name) {
  var veLai = function () { go(function () { return scrPayView(name); }, true); };
  var k = document.getElementById('pvKhopSk');
  if (k) k.onclick = function () { hsNoiSaoKeCoc(tt.ncc, name, veLai); };
  var n = document.getElementById('pvNoiHd');
  if (n) n.onclick = async function () {
    if (!(tt.hoa_don || []).length) return baoTin('Chưa có hoá đơn đã ghi sổ còn nợ của ' + (tt.ten_ncc || tt.ncc) + '. Hoá đơn về từ m-invoice thì ghi sổ tờ đó trước rồi quay lại đây.');
    var ma = await hoiChon('Nối hoá đơn về sau',
      'Chọn tờ hoá đơn của khoản trả trước này. Máy cấn tối đa ' + money(tt.con_coc) + ' đ vào tờ đó, công nợ giảm ngay, không chuyển thêm tiền.',
      tt.hoa_don.map(function (x) {
        return { k: x.name, nhan: (x.bill_no ? 'HĐ ' + x.bill_no : x.name) + (x.cung_don ? ' · cùng đơn mua' : ''),
          mo_ta: x.name + ' · ' + x.ngay + ' · còn nợ ' + money(x.con_no) + ' đ', icon: x.cung_don ? '🔗' : '🧾' };
      }));
    if (!ma) return;
    var hd = tt.hoa_don.filter(function (x) { return x.name === ma; })[0];
    var ds;
    try { ds = await api('vagabond.coc_app.danh_sach', { ncc: tt.ncc }); }
    catch (e) { return baoTin(errMsg(e) || 'Chưa đọc được khoản trả trước.'); }
    return hsChonCanCoc(tt.ncc, [{ hoa_don: ma, so_tien: Math.min(Number(hd.con_no), Number(tt.con_coc)) }], veLai, ds, name);
  };
}

/* v830: khoi "Hoa don da noi" va nut Go hoa don da noi. Go bang Unreconcile
   Payment loi (coc_app.go_hoa_don_da_noi): tien da chi va but toan chi giu
   nguyen, hoa don quay lai con no de noi dung phieu. */
function pvKhoiGoHd(ds, loi) {
  var html = '<div class="sec">Hoá đơn đã nối</div><div class="card" style="padding:13px 14px">';
  if (!ds) return html + '<div style="font-size:13px;color:#b3261e">' + h(loi || 'Chưa đọc được hoá đơn đã nối.') + '</div></div>';
  /* Luat 17: mot dong dem so cong vai to dau, nut ngay sau; danh sach day du
     (co the vai chuc to) thu vao "Xem" va nam DUOI nut. */
  var tong = ds.reduce(function (t, x) { return t + (Number(x.tien) || 0); }, 0);
  html += '<div style="font-size:13.5px;line-height:1.6">🧾 <b>' + ds.length + ' hoá đơn</b> · ' + money(tong) + ' đ: ' +
    h(pvRutGon(ds.map(function (x) { return x.hoa_don; }), 2)) + '</div>';
  html += '<div style="font-size:13px;color:#667085;margin-top:4px;line-height:1.55">Nối nhầm thì gỡ ra rồi nối lại đúng phiếu. ' +
    'Tiền đã chi và bút toán chi giữ nguyên, hoá đơn quay lại còn nợ.</div>';
  var khoa = ds.filter(function (x) { return x.khoa; });
  if (khoa.length === ds.length) {
    html += '<div data-gokhoa style="font-size:13px;color:#b54708;margin-top:8px;line-height:1.55">🔒 ' + h(khoa[0].khoa) + '</div>';
  } else {
    html += '<button class="btn gh" id="pvGoHd" style="margin:12px 0 0">↩️ Gỡ hoá đơn đã nối</button>';
  }
  if (ds.length > 2) {
    html += '<details id="pvGoDs" style="margin-top:6px;font-size:13px"><summary style="min-height:44px;line-height:44px;cursor:pointer">Xem ' + ds.length + ' hoá đơn đã nối</summary>' +
      ds.map(function (x) { return '<div data-gods style="line-height:1.7">' + h(x.hoa_don) + ' · ' + money(x.tien) + ' đ</div>'; }).join('') + '</details>';
  }
  return html + '</div>';
}

function pvNoiGoHd(ds, name) {
  var nut = document.getElementById('pvGoHd');
  if (!nut) return;
  nut.onclick = async function () {
    /* Cham hai lan lien: chi mo mot chuoi hop, khong chong hai bo hop len nhau. */
    if (nut._dang || nut._hoi) return;
    nut._hoi = true;
    try { await pvHoiGoHd(nut, ds, name); } finally { nut._hoi = false; }
  };
}

async function pvHoiGoHd(nut, ds, name) {
  var ma = ds.length === 1 ? ds[0].hoa_don : await hoiChon('Gỡ hoá đơn đã nối',
    'Chọn tờ hoá đơn đã nối nhầm vào phiếu ' + name + '.',
    ds.map(function (x) { return { k: x.hoa_don, nhan: x.hoa_don, mo_ta: 'Đang nối ' + money(x.tien) + ' đ', icon: '🧾' }; }));
  if (!ma) return;
  var x = ds.filter(function (r) { return r.hoa_don === ma; })[0];
  /* #793: to nam trong vung so da khoa, khac cong ty hay nha cung cap thi bao
     ly do ngay, khong hoi ly do go roi moi bi tu choi. */
  if (x.khoa) { baoTin(x.khoa); return; }
  var lyDo = await hoiChu('Lý do gỡ', 'Lý do được ghi vào lịch sử của phiếu.', '', {
    nhieu_dong: true, bat_buoc: true, nut: 'Tiếp tục', goi_y: 'Ví dụ: nối nhầm, đúng ra nối vào phiếu trả trước ngày 05/11',
    kiem: function (v) { return v.length < 5 ? 'Ghi rõ lý do, ít nhất 5 ký tự.' : ''; } });
  if (lyDo == null) return;
  if (!(await hoiCo('Gỡ hoá đơn đã nối', pvCauGoHd(x, ma, name), 'Gỡ hoá đơn', true))) return;
  /* Mat phan hoi thi bam lai giu dung ma lan: may chu tra ket qua cu, khong go hai lan. */
  if (nut._dang) return;
  if (!nut._maLan || nut._maLanCho !== ma + '|' + lyDo) { nut._maLan = hsMaLanCanCoc(); nut._maLanCho = ma + '|' + lyDo; }
  nut._dang = true;
  nut.disabled = true;
  busy(true);
  try {
    var kq = await api('vagabond.coc_app.go_hoa_don_da_noi', { payment_entry: name, hoa_don: ma, ly_do: lyDo, ma_lan: nut._maLan });
    busy(false);
    toast('Đã gỡ ' + kq.hoa_don + ' (' + money(kq.tien) + ' đ). Hoá đơn quay lại còn nợ.', 5000);
    go(function () { return scrPayView(name); }, true);
  } catch (e) { busy(false); nut._dang = false; nut.disabled = false; baoTin(errMsg(e) || 'Chưa gỡ được. Bấm lại để kiểm kết quả.'); }
}

/* THUẦN (#793): câu xác nhận gỡ kèm số trước và sau, để kế toán thấy hoá đơn
   quay lại còn nợ bao nhiêu và phiếu còn bao nhiêu chưa phân bổ. */
function pvCauGoHd(x, ma, name) {
  var c = 'Gỡ ' + ma + ' (' + money(x.tien) + ' đ) khỏi phiếu ' + name + '?';
  var t = x.xem_truoc;
  if (t) {
    c += '\n\nHoá đơn còn nợ: ' + money(t.hd_truoc) + ' đ → ' + money(t.hd_sau) + ' đ' +
      '\nPhiếu chưa phân bổ: ' + money(t.pe_truoc) + ' đ → ' + money(t.pe_sau) + ' đ';
  }
  return c + '\n\nTiền đã chi và bút toán chi giữ nguyên. Hoá đơn sẽ hiện lại ở Dự chi công nợ: ' +
    'nối lại đúng phiếu trước ngày chi để không trả hai lần.';
}

/* THUẦN: lỗi đọc phiếu có phải "không tìm thấy" không (Frappe trả 404, DoesNotExistError). */
function payKhongCo(e) {
  if (!e) return false;
  var t = [e.exc_type, e.exception, e.message, e.status, e.httpStatus].map(function (x) { return String(x == null ? '' : x); }).join(' ');
  return /DoesNotExist|Không tìm thấy|not found|\b404\b/i.test(t);
}

/* v1026: phiếu trả trước đang nằm trong lô chi. Tiền đi theo lô, chuyển lẻ nữa là chi hai lần. */
function pvTheLo(lo, chiDoc) {
  /* v1303: phiếu hoàn tiền mở cho cả Sales, người không vào được Lô chi: chỉ báo, không mời bấm. */
  if (lo && chiDoc) return '<div class="card" data-pvlodoc style="padding:10px 13px;background:#fffbeb;border:1.5px solid #fde68a;font-size:13.5px;color:#92400e;line-height:1.5"><b>Phiếu đang nằm trong lô ' + h(lo) + '.</b> Tiền đi theo lô, không chuyển lẻ.</div>';
  return lo ? '<button type="button" class="card" data-pvlo="' + h(lo) + '" style="display:block;width:100%;text-align:left;font:inherit;padding:10px 13px;background:#fffbeb;border:1.5px solid #fde68a;font-size:13.5px;color:#92400e;line-height:1.5;min-height:44px;cursor:pointer"><b>Phiếu đang nằm trong lô ' + h(lo) + '.</b> Tiền đi theo lô, không chuyển lẻ. Bấm mở lô.</button>' : '';
}
/* ---------- v1187: phiếu trả trước trên màn Hồ sơ thanh toán ----------
   scrHoSoTTView (19-ho-so-tt.js) vẽ thẻ đầu, chuỗi duyệt, tiền đi từ, chuyển tiền
   tới, chứng từ, uỷ nhiệm chi cho cả hai loại. Dưới đây chỉ là phần riêng của phiếu
   trả trước: tình hình chuyển tiền, hoá đơn về sau, nút của đường duyệt phiếu chi. */
async function pvNapPhieu(d) {
  /* Đọc song song ba cửa đã có. Cửa nào hỏng thì báo ở đúng khối đó, màn vẫn mở. */
  var hs = d.ho_so, Q = d.quyen || {}, P = { th: null, tt: null, go: null, goLoi: '' };
  if (hs.chi_doc || !Q.fin) return P;
  var viec = [];
  if (hs.trang_thai === 'Da duyet') viec.push(api('vagabond.duyet_chi.tinh_hinh', { name: hs.ma }).then(function (r) { P.th = r; }, function (e) { P.th = { loi: errMsg(e) || 'Chưa đọc được tình hình chuyển tiền.' }; }));
  if (hs.da_ghi_so) viec.push(api('vagabond.coc_app.tra_truoc_xem', { payment_entry: hs.ma }).then(function (r) { P.tt = r; }, function (e) { P.tt = { loi: errMsg(e) || 'Chưa đọc được tình hình khoản trả trước.' }; }));
  if (hs.da_ghi_so && hs.co_lan_can) viec.push(api('vagabond.coc_app.go_duoc', { payment_entry: hs.ma }).then(function (r) { P.go = (r && r.rows) || []; }, function (e) { P.goLoi = errMsg(e) || 'Chưa đọc được hoá đơn đã nối.'; }));
  await Promise.all(viec);
  return P;
}
function pvDongDon(hs) {
  var don = hs.don_mua || [], tong = Number(hs.tong_don) || 0, tien = Number(hs.tong_tien) || 0, can = Number(hs.da_can) || 0;
  return (don.length ? '<div style="font-size:13px;color:#374151;margin-top:6px">🛒 Đơn mua <b>' + h(pvRutGon(don, 2, 'đơn')) + '</b>' +
      (tong > 0 ? ' · tổng ' + money(tong) + ' đ · trả trước ' + Math.round(tien * 100 / tong) + '%' : '') + '</div>' : '') +
    (hs.da_ghi_so ? '<div style="display:flex;justify-content:space-between;gap:10px;font-size:13px;color:#374151;margin-top:4px">' +
      '<span>Đã cấn vào hoá đơn <b>' + money(can) + ' đ</b></span><span>còn <b>' + money(Math.max(0, tien - can)) + ' đ</b></span></div>' : '');
}
function pvDongPO(x, hs) {
  return '<div class="h2">' + (x.tong_don ? 'Tổng đơn ' + money(x.tong_don) + ' đ' + (x.ngay_don ? ' · đặt ' + hsNgayVn(x.ngay_don) : '') : 'Chưa có hoá đơn') + '</div>' +
    (hs.da_ghi_so && !Number(x.so_tien) ? '<div class="h2" style="color:#047857">Đã cấn hết sang hoá đơn</div>' : '');
}
/* Việc đang chờ kế toán: đứng ngay dưới thẻ đầu để nút nằm trong màn đầu. */
function pvKhoiViec(P) {
  var o = '', th = P.th;
  if (th && th.loi) o += '<div class="sec">Chuyển tiền</div><div class="card" style="padding:12px 14px;font-size:13px;color:#b3261e">' + h(th.loi) + '</div>';
  else if (th) o += '<div class="sec">Chuyển tiền</div><div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.7;color:#374151">' +
    '<div>' + (th.so_unc ? '✅' : '⬜') + ' Uỷ nhiệm chi: <b>' + (th.so_unc ? th.so_unc + ' tờ' : 'chưa có') + '</b></div>' +
    '<div>' + (th.du_tien ? '✅' : '⬜') + ' Ngân hàng báo đã chi: <b>' + money(th.da_chi) + ' đ</b> trên ' + money(th.tong_tien) + ' đ' +
    (th.ma_gd ? ' · giao dịch ' + h(th.ma_gd) : '') + '</div>' + (th.vi_sao_lo ? '<div style="color:#92400e">' + h(th.vi_sao_lo) + '</div>' : '') + '</div>';
  if (P.tt && (P.tt.loi || P.tt.la_tra_truoc)) o += pvKhoiTraTruoc(P.tt);
  if (P.goLoi) o += pvKhoiGoHd(null, P.goLoi);
  else if (P.go && P.go.length) o += pvKhoiGoHd(P.go);
  return o;
}
function pvNoiPhieu(P, hs, Q) {
  if (P.tt && P.tt.la_tra_truoc) pvNoiTraTruoc(P.tt, hs.ma);
  if (P.go && P.go.length) pvNoiGoHd(P.go, hs.ma);
  if (Q.lap) pvNoiThemCT(hs.ma);
  pvTh = P.th && !P.th.loi ? P.th : null;
  var lo = document.querySelector('[data-pvlo]');
  if (lo) lo.onclick = function () { go(function () { return scrLoChiXem(hs.lo); }); };
}
function pvBuocDuoc(hs) {
  return hs.chi_doc || hs.da_ghi_so || hs.trang_thai === 'Huy' ? [] :
    PAYFLOW.filter(function (t) { return t.state === hs.buoc && hasRole(t.role); });
}
function pvNutBuoc(hs) {
  return pvBuocDuoc(hs).map(function (t) {
    return '<button class="btn ' + (t.ok ? '' : 'gh') + '" data-hsv="pv|' + h(t.action) + '" style="flex:' + (t.ok ? 2 : 1) + '">' + (t.ok ? '' : '⛔ ') + h(t.action) + '</button>';
  });
}
async function pvBamBuoc(action, hs) {
  var tr = pvBuocDuoc(hs).filter(function (x) { return x.action === action; })[0];
  if (!tr) return;
  if (tr.cua_rieng) {
    /* Uỷ nhiệm chi đã đính ở khối riêng của màn, không còn khung chọn tệp ở bước này. */
    tdkNap('pvunc', []);
    return pvXacNhan({ paid_amount: hs.tong_tien, party_name: hs.ten_ncc, party: hs.ncc }, hs.ma);
  }
  var lyDo = '';
  if (!tr.ok) {
    lyDo = await promptSheet('Lý do trả lại', 'Nhập lý do để người lập biết cần sửa gì...');
    if (lyDo === null) return;
    if (!lyDo) return toast('Cần nhập lý do trả lại');
  } else if (!await confirmSheet(action + '?', action === 'Duyệt chi'
    ? 'Duyệt chi ' + money(hs.tong_tien) + ' đ cho ' + (hs.ten_ncc || hs.ncc) + (hs.stk_nhan ? ', vào tài khoản ' + hs.stk_nhan + ' ' + (hs.ngan_hang_nhan || '') : '') + '. Chữ ký và con dấu của giám đốc sẽ được in lên chứng từ.'
    : 'Chuyển phiếu sang bước "' + payNhan(tr.next) + '".', action)) return;
  busy(true);
  var kq;
  try { kq = await api('vagabond.phieu_tra_truoc_app.duyet', { name: hs.ma, nut: action, dau: hs.dau || '', ly_do: lyDo }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa bấm được. Tải lại phiếu rồi thử lại.'); }
  busy(false);
  var cau = hsCauTuGhi('Đã duyệt và ký ' + hs.ma, kq && kq.tu_ghi_nhan, 1);
  if (cau) baoTin(cau);
  else toast(action === 'Duyệt chi' ? 'Đã duyệt và ký ' + hs.ma : 'Đã ' + action.toLowerCase() + ' ' + hs.ma, 3200);
  go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}
async function pvChonTkNhan(hs, ds) {
  if (!ds.length) return baoTin('Nhà cung cấp này chưa có tài khoản ngân hàng nào đang dùng. Khai ở màn Nhà cung cấp, mục Tài khoản nhận tiền, rồi mở lại phiếu.');
  var c = await hoiChon('Chuyển tiền tới tài khoản nào',
    'Chỉ hiện tài khoản đang dùng của ' + (hs.ten_ncc || hs.ncc) + '.' + (hs.trang_thai === 'Da duyet' ? ' Giám đốc đã duyệt chi: đổi tài khoản thì phiếu về Chờ giám đốc duyệt để ký lại.' : ''),
    ds.map(function (x) { return { k: x.ma, icon: '🏦', nhan: [x.ngan_hang, x.so_tk].filter(Boolean).join(' · ') || x.ten, mo_ta: x.ten + (x.mac_dinh ? ' · tài khoản mặc định' : '') }; }), hs.tk_nhan);
  if (!c) return;
  busy(true);
  var r;
  try { r = await api('vagabond.ho_so_tt.doi_tk_nhan', { name: hs.ma, tk_hoan: c }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa lưu được tài khoản nhận.'); }
  busy(false);
  toast(r && r.ky_lai ? 'Đã đổi tài khoản nhận. Phiếu về Chờ giám đốc duyệt để ký lại.' : 'Đã chọn tài khoản nhận', 3800);
  go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}
/* Thu mua Uyên 16/12/2026 (APP-261210-000218): người lập phiếu bổ sung chứng từ
 * (hoá đơn, phiếu giao hàng), kế toán duyệt sau. Cùng luật với máy chủ
 * duyet_chi.duoc_them_chung_tu; máy chủ kiểm lại. */
function pvDuocThemCT(d) {
  if (!d || d.payment_type !== 'Pay' || d.party_type !== 'Supplier' || d.docstatus === 2) return false;
  var toi = (typeof S !== 'undefined' && S && S.user) || '';
  return (!!toi && d.owner === toi) || ['AP Officer', 'Purchase User', 'Purchase Manager', 'AP Kiểm soát (FIN)',
    'Accounts Manager', 'Accounts User', 'System Manager'].some(function (v) { return hasRole(v); });
}
function pvKhoiThemCT(laKeToan) {
  var than = '<div style="font-size:13px;color:#4b5563;line-height:1.55;margin-bottom:8px">Hoá đơn, phiếu giao hàng về thì thêm vào đây. ' +
    (laKeToan ? 'Thêm xong thì nối hoá đơn ở khối trên.' : 'Kế toán nối hoá đơn và duyệt sau.') + '</div>' +
    '<div id="pvCTThem"></div><button class="btn gh" id="pvLuuCT" style="margin:8px 0 0">💾 Lưu chứng từ vào phiếu</button>';
  if (laKeToan) return pvGon('📎 Thêm chứng từ (hoá đơn, phiếu giao hàng)', than, 'pvThemCT');
  return '<div class="sec">Việc của bạn</div><div class="card" id="pvThemCT" style="padding:13px 14px">' + than + '</div>';
}
function pvNoiThemCT(name) {
  var khung = document.getElementById('pvCTThem');
  if (!khung) return;
  var o = { nhan: '📎 Chọn tệp chứng từ', goi_y: 'Ảnh chụp hoặc tệp PDF hoá đơn, phiếu giao hàng.', style: 'margin-top:0' };
  tdkNap('pvctthem', []); khung.innerHTML = tdkKhoi('pvctthem', o); tdkNoi(khung, 'pvctthem', o);
  var nut = document.getElementById('pvLuuCT');
  nut.onclick = async function () {
    if (nut._dang) return;
    var tep = (tdkDs('pvctthem') || []).map(function (x) { return typeof x === 'string' ? x : (x && x.url) || ''; }).filter(Boolean);
    if (!tep.length) return baoTin('Chọn tệp chứng từ trước rồi bấm lưu.');
    nut._dang = true; busy(true);
    try {
      var r = await api('vagabond.duyet_chi.them_chung_tu', { name: name, tep: JSON.stringify(tep) });
      busy(false); toast('Đã thêm ' + r.so_tep + ' chứng từ vào phiếu.', 3500);
    } catch (e) { busy(false); nut._dang = false; return baoTin(errMsg(e) || 'Chưa lưu được chứng từ.'); }
    tdkNap('pvctthem', []);
    go(function () { return scrPayView(name); }, true);
  };
}
function pvGon(tieu_de, than, id) {
  return '<details class="card" ' + (id ? 'id="' + id + '" ' : '') + 'style="padding:0 14px"><summary style="min-height:48px;line-height:48px;cursor:pointer;font-size:14px;font-weight:700;color:#3a404e">' +
    tieu_de + '</summary><div style="padding:0 0 12px">' + than + '</div></details>';
}

async function scrPayView(name, cuaDoc) {
  if (cuaDoc === 'apptt' && qvChan('APPTT')) return;
  frame(name, '<div class="emp"><div class="e1">⏳</div></div>');
  var conMan = vgbManNay(scrPayView);
  var d;
  try { d = cuaDoc === 'apptt' ? await api('vagabond.ho_so_tt.phieu_tra_truoc_apptt', { name: name }) : await api('frappe.client.get', { doctype: 'Payment Entry', name: name }); }
  catch (e) {
    /* v714: mã APP-yymmdd-nnnnnn dùng chung cho phiếu chi và hồ sơ thanh toán. Không có phiếu chi
       mang mã này thì đó là hồ sơ: mở màn hồ sơ thay cho màn đứng ở đồng hồ cát. Lỗi khác thì
       nói ra bằng chữ. */
    if (payKhongCo(e)) return scrHoSoTTView(name, cuaDoc);
    frame(name, '<div class="emp"><div class="e1">⚠️</div><div class="e2">Chưa mở được phiếu chi này</div>' +
      '<div style="font-size:13px;color:#667085;margin-top:8px;padding:0 18px">' + h(errMsg(e) || 'Kiểm tra mạng rồi mở lại.') + '</div></div>');
    return;
  }
  if (!conMan()) return;
  /* Chan ca o man chi tiet: mo bang duong dan cu hoac bang lich su trinh
     duyet thi van khong duoc bay nut duyet chi len mot phieu THU tien. */
  if (d && d.payment_type !== 'Pay') {
    frame(name, '<div class="emp"><div class="e1">🧾</div>' +
      '<div class="e2">Đây là phiếu THU tiền khách, không phải phiếu chi</div>' +
      '<div style="font-size:13px;color:#8a90a0;margin-top:8px;line-height:1.6;padding:0 18px">' +
      'Màn Duyệt phiếu chi chỉ dành cho tiền đi ra. Phiếu thu tiền khách do máy ' +
      'tự tạo khi đối soát sao kê, kế toán xử lý ở màn khác.</div></div>');
    return;
  }
  /* v1187: phiếu trả trước vẽ bằng màn Hồ sơ thanh toán. Máy chủ kiểm đơn mua thật;
     không khớp (sai nhà cung cấp, đơn huỷ) thì trả khong_phai và vẽ như phiếu thường. */
  if (d.chi_doc ? d.party_type === 'Supplier' : pvLaTraTruoc(d)) {
    var ho;
    try { ho = cuaDoc === 'apptt' ? await api('vagabond.ho_so_tt.chi_tiet_apptt', { name: name }) : await api('vagabond.ho_so_tt.chi_tiet', { name: name }); }
    catch (e) {
      if (!conMan()) return;
      frame(name, '<div class="emp"><div class="e1">⚠️</div><div class="e2">Chưa mở được phiếu trả trước này</div>' +
        '<div style="font-size:13px;color:#667085;margin-top:8px;padding:0 18px">' + h(errMsg(e) || 'Kiểm tra mạng rồi mở lại.') + '</div></div>');
      return;
    }
    if (!conMan()) return;
    if (!ho.khong_phai) return scrHoSoTTView(name, cuaDoc, ho);
  }
  var files = d.chi_doc ? d.tep : await getList('File', { fields: ['file_url', 'file_name'], filters: { attached_to_doctype: 'Payment Entry', attached_to_name: name }, limit_page_length: 20 });
  var acts = d.chi_doc ? [] : PAYFLOW.filter(function (t) { return t.state === d.workflow_state && hasRole(t.role); });
  /* v830: go hoa don da noi nham (chi Dung 15/12, APP-26-11-167). Chi hien
     khi phieu co lan can tren app; may chu tra dung cac to go duoc. Khoi dat
     NGAY DUOI the so tien, TRUOC danh sach "Hoa don thanh toan" (luat 17,
     Codex 4934100205): phieu noi 60 to thi nut van o man dau. */
  var goDs = null, khoiGo = '';
  if (d.docstatus === 1 && d.party_type === 'Supplier' && d.vgb_lan_can_coc && hsCoQuyenCanCoc()) {
    try { goDs = (await api('vagabond.coc_app.go_duoc', { payment_entry: name })).rows || []; }
    catch (e) { goDs = null; khoiGo = pvKhoiGoHd(null, errMsg(e)); }
    if (goDs && goDs.length) khoiGo = pvKhoiGoHd(goDs);
  }
  var refs = (d.references || []).map(function (r) {
    return '<div class="kv"><span style="flex:1;text-align:left;color:#16181d">' + h(r.reference_name) + '</span><b>' + money(r.allocated_amount) + '</b></div>';
  }).join('');
  var imgs = files.filter(function (f) { return /\.(jpe?g|png|webp|gif)$/i.test(f.file_url || ''); });
  var docs2 = files.filter(function (f) { return imgs.indexOf(f) < 0; });
  var html = '<div class="card">' +
    '<div style="padding:16px 14px;background:#E4F9FD"><div style="font-size:12.5px;color:#4E7C88;margin-bottom:4px">Số tiền chi</div>' +
    '<div style="font-size:28px;font-weight:800;color:#0B7C93">' + money(d.paid_amount) + ' đ</div></div>' +
    '<div class="kv"><span>Số phiếu</span><b>' + h(d.name) + '</b></div>' +
    '<div class="kv"><span>Ngày</span><b>' + dmy(d.posting_date) + '</b></div>' +
    '<div class="kv"><span>Người nhận</span><b>' + h(d.party_name || d.party || '-') + '</b></div>' +
    (d.custom_loai_chi ? '<div class="kv"><span>Loại chi</span><b>' + h(d.custom_loai_chi) + '</b></div>' : '') +
    '<div class="kv"><span>Hình thức</span><b>' + h(d.mode_of_payment || '-') + '</b></div>' +
    '<div class="kv"><span>Tài khoản chi</span><b>' + h(d.paid_from || '-') + '</b></div>' +
    '<div class="kv"><span>Trạng thái</span><b>' + h(payNhan(d.workflow_state)) + '</b></div>' +
    '<div class="kv"><span>Người lập</span><b>' + h(d.nguoi_lap_ten || d.owner) + '</b></div>' +
    '</div>' + khoiGo +
    (refs ? '<div class="sec">Hoá đơn thanh toán</div><div class="card">' + refs + '</div>' : '') +
    (d.remarks ? '<div class="sec">Diễn giải</div><div class="card"><div style="padding:12px 14px;font-size:14.5px;line-height:1.55;color:#3a404e">' + h(String(d.remarks).replace(/<[^>]*>/g, '')) + '</div></div>' : '') +
    (files.length ? '<div class="sec">Chứng từ đính kèm (' + files.length + ')</div><div class="card"><div class="att">' +
      imgs.map(function (f) { return '<a href="' + h(f.file_url) + '" target="_blank"><img src="' + h(f.file_url) + '"></a>'; }).join('') + '</div>' +
      docs2.map(function (f) { return '<div class="kv"><span style="flex:1;text-align:left">📎 ' + h(f.file_name) + '</span><a href="' + h(f.file_url) + '" target="_blank"><b style="color:#0B7C93">Mở</b></a></div>'; }).join('') +
      '</div>' : '') +
    '<button class="btn gh" id="pvPrint" style="margin-bottom:10px">Xem bản in đầy đủ</button>';
  /* BUOC CHUYEN TIEN. Phieu da co chu ky giam doc, gio la viec cua ke
     toan: chuyen tien that, dinh to uy nhiem chi, doi chieu giao dich ngan
     hang. Man noi ro dang thieu cai nao chu khong de nguoi ta bam roi mo
     doan cau bao loi. */
  var chuyenTien = !d.chi_doc && d.workflow_state === 'Đã duyệt chi - chờ chuyển tiền' && hasRole('AP Kiểm soát (FIN)');
  var viecTT = '';
  if (chuyenTien) {
    var th = null;
    try { th = await api('vagabond.duyet_chi.tinh_hinh', { name: name }); } catch (e) { th = null; }
    viecTT = '<div class="sec">Chuyển tiền</div><div class="card" style="padding:13px 14px">' +
      '<div style="font-size:13.5px;color:#3a404e;line-height:1.6">Giám đốc đã duyệt chi. ' +
      'Chuyển tiền xong thì đính tờ uỷ nhiệm chi vào đây, máy dò giao dịch ngân hàng mang mã phiếu, ' +
      'đủ hai thứ thì phiếu mới ghi sổ.</div>' +
      (th ? '<div style="margin-top:10px;display:flex;flex-direction:column;gap:6px;font-size:13.5px">' +
        '<div>' + (th.so_unc ? '✅' : '⬜') + ' Uỷ nhiệm chi: <b>' + (th.so_unc ? th.so_unc + ' tờ' : 'chưa có') + '</b></div>' +
        '<div>' + (th.du_tien ? '✅' : '⬜') + ' Ngân hàng báo đã chi: <b>' + money(th.da_chi) + ' đ</b> trên ' + money(th.tong_tien) + ' đ' +
        (th.ma_gd ? ' · giao dịch ' + h(th.ma_gd) : '') + '</div>' + (th.vi_sao_lo ? '<div style="color:#92400e">' + h(th.vi_sao_lo) + '</div>' : '') + '</div>' : '') +
      '<div id="pvUnc" style="margin-top:12px"></div>' +
      '</div>';
    pvTh = th;
  }

  html += viecTT;

  var ft = acts.map(function (t) {
    return '<button class="btn ' + (t.ok ? 'gr' : 'dg') + '" data-act="' + h(t.action) + '" style="margin-bottom:9px">' + h(t.action) + '</button>';
  }).join('');
  /* v830 (anh Viet 16/12): man con viec lam duoc trong than (Go hoa don da noi)
     thi thanh day khong ghi "Khong co thao tac", tranh nguoi dung tuong khong lam gi duoc. */
  var coViecTrongMan = !!(goDs && goDs.length);
  var b = frame(name, html, { footer: ft || (coViecTrongMan ? '' : '<button class="btn gh" disabled>Không có thao tác cho vai trò của bạn</button>') });
  if (goDs && goDs.length) pvNoiGoHd(goDs, name);
  if (chuyenTien) {
    var khungUnc = document.getElementById('pvUnc');
    if (khungUnc) {
      var oUnc = {
        nhan: '📎 Đính uỷ nhiệm chi',
        goi_y: 'Tải tờ uỷ nhiệm chi từ e-banking về rồi chọn ở đây. Đính đúng tờ uỷ nhiệm chi, đừng đính bảng báo giá.',
        style: 'margin-top:0'
      };
      tdkNap('pvunc', []);
      khungUnc.innerHTML = tdkKhoi('pvunc', oUnc);
      tdkNoi(khungUnc, 'pvunc', oUnc);
    }
  }
  if (d.chi_doc) document.getElementById('pvPrint').remove();
  else document.getElementById('pvPrint').onclick = function () {
    window.open('/printview?doctype=Payment%20Entry&name=' + encodeURIComponent(name) + '&format=' + encodeURIComponent('Vagabond - Chứng từ thanh toán') + '&no_letterhead=0&_lang=vi', '_blank');
  };
  var f = root.querySelector('.vf');
  if (f) f.onclick = async function (e) {
    var t = e.target.closest('[data-act]'); if (!t) return;
    var action = t.dataset.act;
    var tr = acts.filter(function (x) { return x.action === action; })[0];
    if (tr && tr.cua_rieng) return pvXacNhan(d, name);
    var reason = null;
    if (!tr.ok) {
      reason = await promptSheet('Lý do trả lại', 'Nhập lý do để người lập biết cần sửa gì...');
      if (reason === null) return;
      if (!reason) return toast('Cần nhập lý do trả lại');
    } else {
      var msg = action === 'Duyệt chi'
        ? 'Duyệt chi ' + money(d.paid_amount) + ' đ cho ' + (d.party_name || d.party) + '. Chữ ký và con dấu của anh sẽ được in lên chứng từ.'
        : 'Chuyển phiếu sang bước "' + tr.next + '".';
      if (!await confirmSheet(action + '?', msg, action)) return;
    }
    busy(1);
    try {
      if (reason) {
        await api('frappe.desk.form.utils.add_comment', { reference_doctype: 'Payment Entry', reference_name: name, content: 'Trả lại: ' + reason, comment_email: S.user, comment_by: S.user });
      }
      await api('frappe.model.workflow.apply_workflow', { doc: d, action: action });
      busy(0);
      toast(action === 'Duyệt chi' ? 'Đã duyệt và ký ' + name : 'Đã ' + action.toLowerCase() + ' ' + name, 3200);
      back();
    } catch (err) { busy(0); toast(errMsg(err), 4200); }
  };
}

