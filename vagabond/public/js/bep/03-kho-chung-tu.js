/* ---------- 5c. Xuat kho: xuat huy va xuat dieu chuyen noi bo ----------

Hai luat khac nhau, co y:
- Xuat huy: luu la ghi so ngay (29/12/2026); ban thanh pham khong co ton thi tach ra nguyen lieu (02/01/2027).
- Dieu chuyen: ghi so ngay, vi hang chi doi kho chu khong mat di.
*/
var XK = { boot: null, gio: [], kho: '', khoNhan: '', lyDo: '', ghiChu: '', anh: '', yc: '', giay: null };

async function xkBoot() {
  if (!XK.boot) XK.boot = await api('vagabond.xuat_kho.khoi_dong');
  return XK.boot;
}

function vxSo(n) {
  n = Number(n || 0);
  var s = (Math.round(n * 1000) / 1000).toString();
  var p = s.split('.');
  p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return p.join(',');
}

function vxKhoOpt(ds, chon) {
  var s = '<option value="">-- chọn kho --</option>';
  for (var i = 0; i < ds.length; i++) {
    s += '<option value="' + h(ds[i].name) + '"' + (ds[i].name === chon ? ' selected' : '') + '>' +
      h(ds[i].warehouse_name || ds[i].name) + '</option>';
  }
  return s;
}

function khoGiuCuaToi() { return (S.me && S.me.khoGiu) ? S.me.khoGiu : []; }
function laKhoCuaToi(k) { var g0 = khoGiuCuaToi(); return !!(k && g0.length && g0.indexOf(k) >= 0); }
function vxKhoXuatOpt(ds, chon) {
  var g0 = khoGiuCuaToi();
  if (g0.length) {
    var loc = (ds || []).filter(function (x) { return g0.indexOf(x.name) >= 0; });
    if (loc.length) ds = loc;
  }
  return vxKhoOpt(ds, chon);
}
try {
  window.vgbLapPhieuChuyen = function (khoXuat, khoNhan) {
    ckPhieuMoi(khoXuat || '', khoNhan || '', '');
    go(scrXkCkNew);
  };
} catch (eW) { }

function vxDongHtml() {
  if (!XK.gio.length) {
    return '<div style="text-align:center;color:#98a2b3;padding:22px 0;font-size:14px">' +
      'Chưa có món nào. Bấm <b>Thêm hàng</b> ở dưới.</div>';
  }
  var s = '';
  for (var i = 0; i < XK.gio.length; i++) {
    var d = XK.gio[i];
    var tach = !!(d.ma && d.ct && !(d.ton > 0));
    var ton = !d.ma ? '' : tach || d.ton == null ? (d.dvt ? ' · ' + h(d.dvt) : '') : ' · tồn ' + vxSo(d.ton) + ' ' + h(d.dvt || '');
    /* Câu dài xuống hàng riêng dưới ô số, tên món không bị cắt: bếp phải so được đúng món với tờ giấy. */
    var duoi = (tach ? '<div>Chưa có trong kho, tách ra nguyên liệu</div>' : '') + (d.giay ? '<div>Giấy ghi: ' + h(d.giay) + '</div>' : '') +
      (d.nhac && d.nhac.length ? '<div style="color:#b45309">' + h(d.nhac.join('. ')) + '</div>' : '') +
      (d.nhac && !d.ma ? '<button class="vxb o" data-chon="' + i + '" style="margin-top:6px;min-height:44px">Chọn món</button>' : '');
    s += '<div class="vxr"' + (duoi ? ' style="flex-wrap:wrap"' : '') + '>' + anhMon(d.anh) + '<div class="t"><b' + (duoi ? ' style="white-space:normal"' : '') + '>' + h(d.ten || d.ma || 'Chưa rõ món') + '</b>' +
      '<i>' + h(d.ma) + ton + '</i></div>' +
      '<input class="vxq" type="text" data-oso="1" inputmode="decimal" min="0" step="any" ' +
      'aria-label="Số lượng" value="' + (d.sl == null ? '' : d.sl) + '" data-sl="' + i + '">' +
      '<button class="vxx" aria-label="Bỏ dòng này" data-bo="' + i + '">&times;</button>' +
      (duoi ? '<div style="flex:1 1 100%;font-size:13px;line-height:1.5;color:#667085">' + duoi + '</div>' : '') + '</div>';
  }
  return s;
}

function vxNoiDong(body) {
  var o = body.querySelector('#vxDong');
  if (o) o.innerHTML = vxDongHtml();
  vxNoiSuKien(body);
}

function vxNoiSuKien(body) {
  var qs = body.querySelectorAll('[data-sl]');
  for (var i = 0; i < qs.length; i++) {
    qs[i].onchange = function () {
      XK.gio[+this.dataset.sl].sl = this.value === '' ? null : Number(this.value);
    };
  }
  var cs = body.querySelectorAll('[data-chon]');
  for (var k = 0; k < cs.length; k++) {
    cs[k].onclick = function () { if (XK.chonLai) XK.chonLai(+this.dataset.chon); };
  }
  var bs = body.querySelectorAll('[data-bo]');
  for (var j = 0; j < bs.length; j++) {
    bs[j].onclick = function () {
      XK.gio.splice(+this.dataset.bo, 1);
      vxNoiDong(body);
    };
  }
}

/* Man chon hang: chi liet ke ma CON TON trong kho da chon.
   o.btp: màn Xuất huỷ, gõ tìm thì có thêm bán thành phẩm không tồn nhưng có công thức (dấu ct).
   o.thay: chọn lại món cho dòng thứ mấy của phiếu, giữ số lượng đã có; o.tim: chữ tìm sẵn. */
function scrXkChonHang(kho, quayVe, o) {
  o = o || {};
  vgbCss();
  var body = frame('Thêm hàng', '<div class="vxf">' +
    srchBox('vxQ', 'Gõ tên hoặc mã hàng, ví dụ banh o', o.tim || '', true) +
    '<div id="vxKq" style="margin-top:12px"></div></div>');
  var q = body.querySelector('#vxQ');
  var kq = body.querySelector('#vxKq');
  var ds = [];
  /* Tran may chu dang tra ve. Bang dung con so ben xuat_kho.tim_hang, de
     man hinh biet luc nao danh sach BI CAT chu khong phai het hang. */
  var XK_TRAN = 200;
  var choTim = null;

  function themMon(x) {
    for (var m = 0; m < XK.gio.length; m++) {
      if (XK.gio[m].ma === x.ma) { toast('Món này đã có trong phiếu.'); return; }
    }
    /* Mang anh theo vao gio: dong hang trong phieu phai co anh mon (nguyen
       tac thiet ke 03/09/2026). */
    var moi = { ma: x.ma, ten: x.ten, dvt: x.dvt, ton: x.ton, sl: 1, anh: x.anh || '' };
    if (x.ct) moi.ct = 1;
    var cu = o.thay != null && XK.gio[o.thay];
    if (cu) {
      moi.sl = cu.sl; moi.giay = cu.giay;
      /* Chọn món rồi mới biết đơn vị kho: dòng đọc từ giấy chưa quy đổi số nên mời xem lại. */
      moi.nhac = ['Xem lại số lượng theo ' + (x.dvt || 'đơn vị kho')];
      XK.gio[o.thay] = moi;
    } else XK.gio.push(moi);
    toast('Đã thêm ' + (x.ten || x.ma));
    back();
  }

  async function tim() {
    var dang = (q.value || '');
    kq.innerHTML = '<div style="text-align:center;color:#98a2b3;padding:18px">Đang tìm...</div>';
    ds = (await api('vagabond.xuat_kho.tim_hang',
      { kho: kho, tu_khoa: dang, gioi_han: XK_TRAN, btp: o.btp ? 1 : 0 })) || [];
    /* Go tiep trong luc dang hoi thi bo ket qua cu di, khong ve de len ket
       qua moi hon. */
    if ((q.value || '') !== dang) return;
    if (!ds.length) {
      kq.innerHTML = '<div style="text-align:center;color:#98a2b3;padding:18px;font-size:14px">' +
        (dang
          ? 'Không có mã nào còn tồn khớp với <b>' + h(dang) + '</b> trong kho này' + (o.btp ? ', cũng không có bán thành phẩm nào tên như vậy.' : '.')
          : 'Kho này không còn tồn mã nào.' + (o.btp ? ' Gõ tên để tìm bán thành phẩm.' : '')) + '</div>';
      return;
    }
    var anh = {};
    try {
      var its = await getList('Item', { fields: ['name', 'image'], filters: { name: ['in', ds.map(function (x) { return x.ma; })] }, limit_page_length: 0 });
      its.forEach(function (x) { if (x.image) anh[x.name] = x.image; });
    } catch (e) { }
    ds.forEach(function (x) { x.anh = anh[x.ma] || ''; });
    var MAU = ['#e0f2fe', '#fce7f3', '#ecfdf3', '#fef0c7', '#ede9fe', '#fee4e2'];
    var s = '<div class="vxg">';
    for (var i = 0; i < ds.length; i++) {
      var x = ds[i];
      var a = anh[x.ma] ?
        '<img class="vxga" src="' + h(anh[x.ma]) + '" loading="lazy">' :
        '<div class="vxga t" style="background:' + MAU[i % MAU.length] + '">🍰</div>';
      s += '<div class="vxgi" data-th="' + i + '">' + a +
        '<div class="vxgn">' + h(x.ten || x.ma) + '</div>' +
        '<div class="vxgm">' + h(x.ma) + '</div>' +
        (x.ct ? '<div class="vxgt" style="color:#b45309">Theo công thức</div></div>' :
          '<div class="vxgt' + (x.ton > 0 ? '' : ' r') + '">Tồn ' + vxSo(x.ton) + ' ' + h(x.dvt || '') + '</div></div>');
    }
    /* NOI RO KHI DANH SACH BI CAT.

       Ngay 26/08/2026 Sales bao "ben xuat huy dang bi thieu ma cac san pham
       nhu banh o, banh nuong". Khong ma nao thieu ca: tran cu la 60 dong xep
       theo van chu cai, ma ten banh nao cung bat dau bang chu "Banh", nen 60
       dong dau la het sach Croissant va Banh O nam qua khoi vach cat.

       Cat thi van phai cat, nhung cat ma im lang thi nguoi dung doc thanh
       "he thong thieu ma". Nen no phai tu noi ra. */
    s += '</div>';
    if (ds.length >= XK_TRAN) {
      s += '<div style="font-size:12.5px;color:#b45309;background:#fffbeb;' +
        'border:1px solid #fde68a;border-radius:9px;padding:9px 11px;margin-top:10px;line-height:1.55">' +
        'Kho này còn nhiều hơn ' + XK_TRAN + ' mã, đây mới là ' + XK_TRAN + ' mã đầu. ' +
        'Gõ tên hoặc mã vào ô tìm ở trên để lọc, ví dụ <b>banh o</b> hoặc <b>BAWC</b>.</div>';
    }
    kq.innerHTML = s;
    var rs = kq.querySelectorAll('[data-th]');
    for (var j = 0; j < rs.length; j++) {
      rs[j].onclick = function () { themMon(ds[+this.dataset.th]); };
    }
  }

  async function quet() {
    var code = await scanBarcode(null);
    if (!code) return;
    var ic = await itemByBarcode(String(code).trim());
    if (!ic) { toast('Chưa nhận ra mã ' + code); return; }
    for (var i = 0; i < ds.length; i++) if (ds[i].ma === ic) return themMon(ds[i]);
    var them = (await api('vagabond.xuat_kho.tim_hang',
      { kho: kho, tu_khoa: ic, gioi_han: XK_TRAN, btp: o.btp ? 1 : 0 })) || [];
    for (var j = 0; j < them.length; j++) if (them[j].ma === ic) return themMon(them[j]);
    toast(ic + ' không còn tồn trong kho này');
  }

  /* TIM NGAY KHI GO, khong bat cho bam Enter.

     Ban cu chi tim khi bam Enter. Tren may tinh o quay va tren dien thoai,
     Sales go xong nhin thay danh sach mac dinh van y nguyen va ket luan la
     "khong co ma do". Anh chup man hinh 26/08 thay ro: o tim dang co chu
     ma luoi ben duoi van la danh sach chua loc.

     Cho 320 mi li giay roi moi hoi, de go mot tu khong thanh nam luot hoi.
     Man Don tiec da lam dung kieu nay tu truoc, nay hai man giong nhau. */
  q.oninput = function () {
    if (choTim) clearTimeout(choTim);
    choTim = setTimeout(tim, 320);
  };
  q.onkeydown = function (e) {
    if (e.key !== 'Enter') return;
    if (choTim) clearTimeout(choTim);
    tim();
  };
  var sb = body.querySelector('#vxQscan');
  if (sb) sb.onclick = quet;
  tim();
}

/* Tab dung chung cho cac danh sach xuat kho */
function vxTabsHtml(TB, cur, dem) {
  return '<div class="vtb">' + TB.map(function (t) {
    return '<div class="vt' + (cur === t.k ? ' on' : '') + '" data-tb="' + t.k + '">' +
      h(t.ten) + (dem[t.k] != null ? ' <b>' + dem[t.k] + '</b>' : '') + '</div>';
  }).join('') + '</div>';
}
async function vxDsHuy(loai) {
  var moc = new Date(Date.now() - 30 * 864e5).toISOString().slice(0, 10);
  var ds = [];
  try {
    ds = await getList('Stock Entry', {
      fields: ['name', 'posting_date', 'from_warehouse', 'to_warehouse'],
      /* Loc them `vgb_muc_dich_xuat` trong cho tab huy.
         Ben may chu da va dung cho nay ngay 02/09/2026: xuat dung noi bo
         cung la "Material Issue", nen banh Marketing mang di chup nam lan
         trong danh sach hang huy. Hai tab kia doc qua may chu nen da an
         theo; rieng tab "Đã huỷ" goi thang Stock Entry o day nen khong an
         duoc cai va do. */
      filters: loai === 'huy'
        ? { docstatus: 2, purpose: 'Material Issue', vgb_muc_dich_xuat: ['in', ['', null]], vgb_hd_tru_bu: ['in', ['', null]], posting_date: ['>=', moc] }
        : { docstatus: 2, purpose: 'Material Transfer', posting_date: ['>=', moc] },
      limit_page_length: 40, order_by: 'modified desc'
    });
  } catch (e) { }
  return ds.map(function (x) {
    return { name: x.name, posting_date: x.posting_date, from_warehouse: shortWh(x.from_warehouse) || '',
      to_warehouse: shortWh(x.to_warehouse) || '', so_dong: 0, nguoi_tao: '', docstatus: 2, trang_thai: 'Đã huỷ' };
  });
}
function vxTheRow(d, tag) {
  var meta = [d.posting_date, d.so_dong ? d.so_dong + ' món' : '', d.nguoi_tao].filter(Boolean).join(' · ');
  return '<div class="vxr" data-xem="' + h(d.name) + '"><div class="t">' +
    '<b>' + h(d.tieu_de || d.name) + '</b>' +
    '<i>' + h(meta) + '</i></div>' + tag + '</div>';
}



/* ----- Xuat huy ----- */
async function scrXkHuyList() {
  vgbCss();
  frame('Xuất huỷ', '<div class="emp"><div class="e1">⏳</div></div>');
  await xkBoot();
  var ds = [], G = { ds: [], hong: [] };
  try { ds = (await api('vagabond.xuat_kho.ds_phieu', { loai: 'huy', gioi_han: 40 })) || []; } catch (e) { }
  try { G = Object.assign(G, await api('vagabond.giay_huy.cho')); } catch (e) { G.loi = 1; }
  var D = {
    giay: G.ds,
    cho: ds.filter(function (x) { return x.docstatus === 0; }),
    xong: ds.filter(function (x) { return x.docstatus === 1; }),
    huy: await vxDsHuy('huy')
  };
  /* Phiếu mới ghi sổ ngay; tab Chờ ghi sổ chỉ còn phiếu lập trước 29/12/2026. */
  if (!XK.tabH) XK.tabH = G.ds.length || G.hong.length ? 'giay' : D.cho.length ? 'cho' : 'xong';
  var dem = { giay: G.ds.length + G.hong.length, cho: D.cho.length, xong: D.xong.length, huy: D.huy.length };
  var TB = [{ k: 'giay', ten: 'Từ giấy' }, { k: 'cho', ten: 'Chờ ghi sổ' }, { k: 'xong', ten: 'Đã ghi sổ' }, { k: 'huy', ten: 'Đã huỷ' }];
  var TAG = { cho: ['c', 'Chờ ghi sổ'], xong: ['d', 'Đã ghi sổ'], huy: ['x', 'Đã huỷ'] };

  function listHtml() {
    if (XK.tabH === 'giay') return xkGiayHtml(G);
    var ls = D[XK.tabH] || [];
    if (!ls.length) {
      return '<div style="text-align:center;color:#98a2b3;padding:40px 20px;font-size:14px">' +
        (XK.tabH === 'cho' ? 'Không có phiếu nào chờ ghi sổ.<br>Phiếu mới lưu xong là trừ kho ngay.' :
          XK.tabH === 'xong' ? 'Chưa có phiếu huỷ nào đã ghi sổ.' : 'Không có phiếu bị huỷ trong 30 ngày qua.') + '</div>';
    }
    var c = TAG[XK.tabH], s = '';
    for (var i = 0; i < ls.length; i++) {
      var x = ls[i];
      x.tieu_de = x.name + (x.from_warehouse ? ' · ' + x.from_warehouse : '');
      s += vxTheRow(x, '<span class="vxtag ' + c[0] + '">' + h(x.trang_thai || c[1]) + '</span>');
    }
    return s;
  }

  var body = frame('Xuất huỷ',
    vxTabsHtml(TB, XK.tabH, dem) + '<div class="vxf" id="vxLst">' + listHtml() + '</div>', {
    fab: 1,
    onFab: function () { XK.gio = []; XK.lyDo = ''; XK.ghiChu = ''; XK.anh = ''; XK.giay = null; go(scrXkHuyNew); }
  });
  body.onclick = function (e) {
    var tb = e.target.closest('[data-tb]');
    if (tb) {
      XK.tabH = tb.dataset.tb;
      var ts = body.querySelectorAll('[data-tb]');
      for (var i = 0; i < ts.length; i++) ts[i].classList.toggle('on', ts[i].dataset.tb === XK.tabH);
      var el = body.querySelector('#vxLst'); if (el) el.innerHTML = listHtml();
      return;
    }
    var ga = e.target.closest('[data-giayanh]');
    if (ga) return rndXemAnh(xkAnhGiay(ga.dataset.giayanh, 1));
    var gb = e.target.closest('[data-giaybo]');
    if (gb) return xkBoGiay(gb.dataset.giaybo, function () { go(scrXkHuyList, true); });
    var gi = e.target.closest('[data-giay]');
    if (gi) return xkMoGiay(gi.dataset.giay);
    var r = e.target.closest('[data-xem]');
    if (r) { var n = r.dataset.xem; go(function () { return scrXkView(n); }); }
  };
}

/* ----- Giấy báo huỷ bếp gửi nhóm Zalo, máy soạn sẵn phiếu (anh Việt chọn 02/01/2027) ----- */
function xkAnhGiay(ten, i) { return '/api/method/vagabond.giay_huy.anh?ten=' + encodeURIComponent(ten) + '&i=' + i; }

/* THUẦN: nội dung tab Từ giấy. */
function xkGiayHtml(G) {
  if (G.loi) return '<div style="text-align:center;color:#b42318;padding:40px 20px;font-size:14px">Chưa tải được giấy báo huỷ. Mở lại màn để thử lại.</div>';
  if (!G.ds.length && !G.hong.length) {
    return '<div style="text-align:center;color:#667085;padding:40px 20px;font-size:14px;line-height:1.6">Không có giấy báo huỷ nào chờ ghi.<br>' +
      'Bếp ghi món, số lượng, lý do lên giấy rồi chụp gửi nhóm Zalo của bếp, khoảng 15 phút sau phiếu soạn sẵn hiện ở đây.</div>';
  }
  return G.ds.map(function (x) {
    var the = x.phieu_cu ? ['x', 'Phiếu cũ đã huỷ'] : x.lap ? ['x', 'Có thể gửi trùng'] : x.can_xem ? ['c', x.can_xem + ' dòng cần xem'] : ['d', 'Đủ số'];
    return '<div class="vxr" data-giay="' + h(x.ten) + '" role="button" tabindex="0" data-phim="1"><div class="t">' +
      '<b style="white-space:normal">' + h(x.mon.slice(0, 2).join(', ') + (x.mon.length > 2 ? ' và ' + (x.mon.length - 2) + ' món' : '')) + '</b>' +
      '<i style="font-size:13px;color:#667085">' + h([dmy(x.ngay), x.kho ? shortWh(x.kho) : x.bep || 'chưa rõ kho', x.ly_do || 'chưa rõ lý do', x.nguoi].filter(Boolean).join(' · ')) + '</i></div>' +
      '<span class="vxtag ' + the[0] + '">' + h(the[1]) + '</span></div>';
  }).join('') + G.hong.map(function (x) {
    return '<div class="vxr" style="flex-wrap:wrap"><div class="t"><b>Giấy máy chưa đọc được</b><i style="font-size:13px;color:#667085">' + h(dmy(x.luc.slice(0, 10)) + (x.loi ? ' · ' + x.loi : '')) + '</i></div>' +
      '<div style="flex:1 1 100%;display:flex;gap:8px;padding-top:8px">' + (x.so_anh ? '<button class="vxb o" style="margin:0;min-height:44px" data-giayanh="' + h(x.ten) + '">Xem ảnh</button>' : '') +
      '<button class="vxb o" style="margin:0;min-height:44px" data-giaybo="' + h(x.ten) + '">Bỏ giấy này</button></div></div>';
  }).join('');
}

async function xkMoGiay(ten) {
  busy(true);
  var g;
  try { g = await api('vagabond.giay_huy.mo', { ten: ten }); busy(false); } catch (e) { busy(false); return baoTin(errMsg(e) || 'Không mở được giấy này'); }
  XK.kho = g.kho || ''; XK.lyDo = g.ly_do || ''; XK.anh = '';
  XK.ghiChu = 'Giấy báo huỷ ngày ' + dmy(g.ngay) + (g.nguoi ? ', ' + g.nguoi + ' ghi' : '');
  XK.giay = { ten: g.ten, so_anh: g.so_anh };
  /* ct: bán thành phẩm chưa có trong kho. Chỉ để ghi chú dưới tên món; máy chủ tự quyết tách hay không. */
  XK.gio = g.dong.map(function (d) {
    return { ma: d.ma, ten: d.ten, dvt: d.dvt, ton: g.kho ? d.ton : null, sl: d.sl, anh: d.anh || '', giay: d.giay, nhac: d.nhac, ct: /^BTP/.test(d.ma) ? 1 : 0 };
  });
  go(scrXkHuyNew);
}

async function xkBoGiay(ten, xong) {
  var ly = await promptSheet('Vì sao bỏ giấy này?', 'Gửi trùng, đọc nhầm, không phải hàng huỷ...');
  if (ly === null) return;
  if (!ly) return toast('Ghi lý do rồi mới bỏ được.', 4000);
  busy(true);
  try { await api('vagabond.giay_huy.bo', { ten: ten, ly_do: ly }); busy(false); toast('Đã bỏ giấy. Không trừ kho.'); xong(); }
  catch (e) { busy(false); baoTin(errMsg(e) || 'Không bỏ được giấy này'); }
}

/* THUẦN: câu hỏi trước khi ghi, từ kết quả xem_xuat_huy. Máy tách món nào, phần nào không trừ, điều gì nên xem trước. */
function xkCauTach(xem, kho) {
  var s = [];
  (xem.tach || []).forEach(function (t) {
    s.push(t.ten + ' ' + vxSo(t.sl) + ' ' + t.dvt + ' chưa có trong kho' + (t.so_nl ? ': trừ ' + t.so_nl + ' nguyên liệu theo công thức' +
      (t.kho_tru.some(function (k) { return k !== kho; }) ? ', ở ' + t.kho_tru.map(shortWh).join(' và ') : '') : '') + '.');
    (t.kho_khac || []).forEach(function (k) { s.push('Món này còn ' + vxSo(k.ton) + ' ' + t.dvt + ' ở ' + shortWh(k.kho) + '. Hàng bỏ lấy từ đó thì bấm Thôi rồi đổi kho.'); });
    if (t.lenh.length) s.push('Món này đang có lệnh sản xuất mở ' + t.lenh.slice(0, 2).join(', ') + '. Mẻ bỏ đi thuộc lệnh đó thì đừng bấm hoàn tất lệnh, kẻo trừ nguyên liệu hai lần.');
  });
  ['dem', 'thieu'].forEach(function (ly) {
    var c = (xem.chua || []).filter(function (x) { return x.ly_do === ly; });
    if (!c.length) return;
    s.push((ly === 'dem' ? 'Không trừ vì đã nằm trong lần kiểm kê: ' : 'Kho không đủ để trừ: ') +
      c.slice(0, 4).map(function (x) { return x.ten + ' ' + vxSo(x.sl) + ' ' + x.dvt; }).join(', ') + (c.length > 4 ? ' và ' + (c.length - 4) + ' món' : '') +
      '. Tiền phần này vẫn được ghi lại, tạm tính.');
  });
  return s.join('\n');
}



async function scrXkHuyNew() {
  vgbCss();
  if (!XK.kho) { try { XK.kho = localStorage.getItem('vgbKhoXuat') || ''; } catch (e) { } }
  frame('Lập phiếu xuất huỷ', '<div class="emp"><div class="e1">⏳</div></div>');
  var b = await xkBoot();
  var ly = '<option value="">-- chọn lý do --</option>';
  for (var i = 0; i < b.ly_do.length; i++) {
    ly += '<option value="' + h(b.ly_do[i]) + '"' + (b.ly_do[i] === XK.lyDo ? ' selected' : '') +
      '>' + h(b.ly_do[i]) + '</option>';
  }
  /* ANH CHUNG MINH NAY LA BAT BUOC (anh Viet 27/08/2026).

     Truoc day o nay ghi "khong bat buoc". Xuat huy la hang roi khoi cong ty
     va gia tri mat that, nen tam anh la thu duy nhat con lai de doi chieu
     khi co ai hoi lai sau ba thang. Khong co anh thi phieu chi con la mot
     dong chu.

     May chu CHUA chan o nay - phep chan nam ben xuat_kho.luu_xuat_huy va
     doi mot dong o do la doi luat cho ca cac duong goi khac. Man hinh chan
     truoc, va noi ro la bat buoc, con viec siet o may chu de mot ban rieng
     sau khi anh Viet duyet. */
  var body = frame('Lập phiếu xuất huỷ',
    '<div class="vxf">' +
    (XK.giay ? '<div class="vf"><div class="vfh"><span class="ic">🧾</span><b>Máy soạn từ giấy bếp gửi</b></div>' +
      '<div class="vfm" style="margin-bottom:8px">So từng dòng với ảnh giấy rồi hãy lưu. Chưa lưu thì kho chưa trừ.</div>' +
      '<div style="display:flex;gap:8px"><button class="vxb o" id="vxGiayXem" style="margin:0;min-height:44px">Xem giấy</button>' +
      '<button class="vxb o" id="vxGiayBo" style="margin:0;min-height:44px">Bỏ giấy này</button></div></div>' : '') +

    '<div class="vf">' +
    '<div class="vfh"><span class="ic">🏬</span><b>Kho xuất</b>' +
    '<span class="bat">Bắt buộc</span></div>' +
    '<select class="vfs" id="vxKho">' + vxKhoXuatOpt(b.kho, XK.kho) + '</select>' +
    '<div class="vfm">Lưu phiếu xong, hàng trừ khỏi kho này ngay.</div>' +
    '</div>' +

    '<div class="vf">' +
    '<div class="vfh"><span class="ic">❓</span><b>Lý do huỷ</b>' +
    '<span class="bat">Bắt buộc</span></div>' +
    '<select class="vfs" id="vxLy">' + ly + '</select>' +
    '</div>' +

    '<div class="vf">' +
    '<div class="vfh"><span class="ic">📷</span><b>Ảnh chứng minh</b>' +
    (XK.giay ? '' : '<span class="bat">Bắt buộc</span>') + '</div>' +
    '<label class="vfa' + (XK.anh ? ' xong' : '') + '" id="vxAnhO">' +
    '<input type="file" accept="image/*" id="vxAnh">' +
    '<div class="i">📷</div>' +
    '<div class="t" id="vxAnhT">' + (XK.anh ? 'Đã có ảnh chứng minh' : XK.giay ? 'Đang dùng ảnh tờ giấy' : 'Chụp hoặc chọn ảnh hàng huỷ') + '</div>' +
    '<div class="p" id="vxAnhP">' + (XK.anh ? 'Chạm để đổi ảnh khác' : XK.giay ? 'Chạm để thay bằng ảnh hàng huỷ' : 'Chạm vào đây để mở máy ảnh') + '</div>' +
    '</label>' +
    '<div id="vxAnhOk">' + (XK.anh ? '<img class="vfanh" alt="Ảnh chứng minh" src="' + h(XK.anh) + '">' : '') + '</div>' +
    '<div class="vfm">Ảnh là thứ duy nhất còn lại để đối chiếu khi có người hỏi lại sau này.</div>' +
    '</div>' +

    '<div class="vf">' +
    '<div class="vfh"><span class="ic">🗑</span><b>Danh sách hàng huỷ</b>' +
    '<span class="bat">Bắt buộc</span></div>' +
    '<div class="vfm" style="margin-bottom:6px">Bán thành phẩm chưa có trong kho cũng chọn được: máy trừ nguyên liệu theo công thức.</div>' +
    '<div id="vxDong">' + vxDongHtml() + '</div>' +
    '<button class="vxb o" id="vxThem" style="margin-top:8px">+ Thêm hàng</button>' +
    '</div>' +

    '<div class="vf">' +
    '<div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div>' +
    '<input class="vfi" id="vxGc" placeholder="Ví dụ: bánh trưng bày hết ngày 03/08" value="' + h(XK.ghiChu) + '">' +
    '</div>' +

    '<button class="vxb r" id="vxLuu">Lưu phiếu, trừ kho ngay</button>' +
    '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:10px">' +
    'Kiểm lại kho và số lượng trước khi lưu. Lập nhầm thì báo quản lý kho huỷ phiếu.</div></div>');

  var eKho = body.querySelector('#vxKho');
  var eLy = body.querySelector('#vxLy');
  var eGc = body.querySelector('#vxGc');

  eKho.onchange = function () {
    if (this.value !== XK.kho && XK.gio.length) {
      if (XK.giay) {
        /* Hàng máy đọc từ giấy thì giữ, chỉ bỏ số tồn của kho cũ. Lúc lưu máy chủ so lại với kho mới. */
        XK.gio.forEach(function (d) { d.ton = null; });
      } else if (XK.kho) {
        XK.gio = [];
        toast('Đổi kho nên phải chọn lại hàng.');
      }
    }
    XK.kho = this.value;
    this.classList.remove('thieu');
    try { localStorage.setItem('vgbKhoXuat', XK.kho); } catch (e) { }
    var seYc = body.querySelector('#vxYc');
    if (seYc && XK.yc) { XK.yc = ''; seYc.value = ''; toast('Đổi kho xuất nên đã bỏ liên kết phiếu yêu cầu.'); }
    vxNoiDong(body);
  };
  eLy.onchange = function () { XK.lyDo = this.value; this.classList.remove('thieu'); };
  eGc.onchange = function () { XK.ghiChu = this.value; };
  vxNoiSuKien(body);

  var chonHang = function (o) {
    XK.kho = eKho.value;
    XK.ghiChu = eGc.value;
    XK.lyDo = eLy.value;
    if (!XK.kho) { toast('Chọn kho xuất trước đã.'); return; }
    var kho = XK.kho;
    o.btp = 1;
    go(function () { return scrXkChonHang(kho, scrXkHuyNew, o); });
  };
  body.querySelector('#vxThem').onclick = function () { chonHang({}); };
  XK.chonLai = function (i) { chonHang({ thay: i, tim: String((XK.gio[i] || {}).giay || '').replace(/[\d.,]+.*$/, '').trim() }); };
  var gx = body.querySelector('#vxGiayXem');
  if (gx) gx.onclick = async function () {
    var i = 1;
    if (XK.giay.so_anh > 1) {
      i = await hoiChon('Xem ảnh nào?', '', Array.from({ length: XK.giay.so_anh }, function (_x, k) { return { k: k + 1, nhan: 'Ảnh ' + (k + 1) }; }), null, true);
      if (!i) return;
    }
    rndXemAnh(xkAnhGiay(XK.giay.ten, i));
  };
  var gbo = body.querySelector('#vxGiayBo');
  if (gbo) gbo.onclick = function () { xkBoGiay(XK.giay.ten, function () { XK.giay = null; XK.gio = []; XK.tabH = 'giay'; go(scrXkHuyList, true); }); };

  body.querySelector('#vxAnh').onchange = async function () {
    var f = this.files && this.files[0];
    if (!f) return;
    var o = body.querySelector('#vxAnhO');
    var t = body.querySelector('#vxAnhT');
    var pp = body.querySelector('#vxAnhP');
    var ok = body.querySelector('#vxAnhOk');
    o.classList.remove('thieu');
    t.textContent = 'Đang tải ảnh lên...';
    pp.textContent = f.name || '';
    ok.textContent = '';
    try {
      XK.anh = await vxUpAnh(f);
      o.classList.add('xong');
      t.textContent = 'Đã có ảnh chứng minh';
      pp.textContent = 'Chạm để đổi ảnh khác';
      /* Cho nhin thay ANH THAT vua chon. Ban cu chi hien mot dong chu, nen
         chon nham anh trong thu vien thi khong ai biet cho den luc quan ly
         mo phieu ra xem. */
      ok.innerHTML = '<img class="vfanh" alt="Ảnh chứng minh" src="' + h(XK.anh) + '">';
    } catch (e) {
      o.classList.add('thieu');
      t.textContent = 'Không tải được ảnh';
      pp.textContent = (e && e.message) || String(e);
    }
  };

  body.querySelector('#vxLuu').onclick = async function () {
    XK.kho = eKho.value; XK.lyDo = eLy.value; XK.ghiChu = eGc.value;
    /* To do o nao con thieu roi keo no vao giua man. Ban cu chi bung mot
       cau toast roi tat sau vai giay, nguoi dung doc xong van khong biet
       phai go vao dau - nhat la khi bieu mau dai hon mot man hinh. */
    var thieu = null;
    var to = function (el, co) {
      if (!el) return;
      el.classList.toggle('thieu', !!co);
      if (co && !thieu) thieu = el;
    };
    to(eKho, !XK.kho);
    to(eLy, !XK.lyDo);
    to(body.querySelector('#vxAnhO'), !XK.anh && !XK.giay);
    if (thieu) {
      try { thieu.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) { }
      if (!XK.kho) toast('Chưa chọn kho xuất.');
      else if (!XK.lyDo) toast('Chưa chọn lý do huỷ.');
      else toast('Phiếu xuất huỷ bắt buộc có ảnh chứng minh.', 4000);
      return;
    }
    if (!XK.gio.length) { toast('Chưa có món nào.'); return; }
    var thieuDong = XK.gio.filter(function (d) { return !d.ma || !(Number(d.sl) > 0); })[0];
    if (thieuDong) { toast(thieuDong.ma ? 'Điền số lượng của ' + (thieuDong.ten || thieuDong.ma) + '.' : 'Còn dòng chưa rõ món: ' + (thieuDong.giay || '') + '. Chọn món hoặc bỏ dòng đó.', 4500); return; }
    /* v1186: chạm là ghi sổ, người lập không tự sửa lại được, nên hỏi lại đúng kho và món (Codex #1197).
       Chốt nội dung gửi TRƯỚC khi hỏi: đồng ý cái gì thì gửi đúng cái đó. */
    var gui = {
      kho: XK.kho, ly_do: XK.lyDo, ghi_chu: XK.ghiChu, anh: XK.anh,
      dong: JSON.stringify(XK.gio.map(function (d) { return { ma: d.ma, sl: d.sl }; }))
    };
    if (XK.giay) gui.giay = XK.giay.ten;
    var ds = XK.gio.slice(0, 8).map(function (d) { return '- ' + (d.ten || d.ma) + ': ' + vxSo(d.sl) + ' ' + (d.dvt || ''); });
    if (XK.gio.length > 8) ds.push('- và ' + (XK.gio.length - 8) + ' món khác');
    var soMon = XK.gio.length, CUA = 'vagabond.xuat_kho.luu_xuat_huy', dang = sdGuiDo(CUA, gui);
    this.disabled = true;
    try {
      /* Lần bấm trước rớt mạng, chưa biết đã ghi chưa: gửi lại đúng nội dung đã đồng ý, kể cả lúc làm mẻ. Xem trước lại
         theo tồn kho mới thì ra câu hỏi khác, thành một phiếu khác cho cùng một mẻ. */
      if (dang && xkCungPhieu(dang, gui)) return xkXongHuy(await api(CUA, dang));
      var hoi = { kho: gui.kho, dong: gui.dong }, xem;
      try { xem = (await api('vagabond.xuat_kho.xem_xuat_huy', hoi)) || {}; }
      catch (e) {
        if (dang && e && e.status >= 400 && e.status < 500) e.message = 'Lần bấm trước rớt mạng, có thể đã ghi xong. Xem danh sách Xuất huỷ trước khi lập lại. ' + (e.message || '');
        throw e;
      }
      if ((xem.lan_dem || []).length) {
        var luc = await hoiChon(xem.bo ? 'Hàng này bỏ lúc nào?' : 'Mẻ bỏ đi làm lúc nào?', xem.bo ? 'Kho vừa kiểm kê và đếm thiếu món này. Bỏ trước lần đếm thì số đếm đã thiếu sẵn phần đó, trừ nữa là trừ hai lần.' :
          'Kho vừa kiểm kê. Mẻ làm trước lần đếm thì số đếm đã thiếu sẵn nguyên liệu đó, trừ nữa là trừ hai lần.',
          xem.lan_dem.map(function (x) { return { k: x.luc, nhan: x.nhan }; }), null, true);
        if (!luc) { this.disabled = false; return; }
        gui.luc_lam = hoi.luc_lam = luc;
        xem = (await api('vagabond.xuat_kho.xem_xuat_huy', hoi)) || {};
      }
      var cau = xkCauTach(xem, gui.kho), het = xem.so_dong === 0;
      if (!await confirmSheet(het ? 'Ghi nhận huỷ, kho không trừ nữa?' : 'Trừ hàng khỏi ' + shortWh(gui.kho) + '?', gui.ly_do + ', ' + soMon + ' món:\n' + ds.join('\n') +
        (cau ? '\n\n' + cau : '') + (het ? '' : '\nGhi sổ xong không tự sửa được, lập nhầm phải nhờ quản lý kho huỷ phiếu.'), het ? 'Ghi nhận' : 'Trừ kho ngay', !het)) {
        this.disabled = false;
        return;
      }
      xkXongHuy(await api(CUA, gui));
    } catch (e) {
      this.disabled = false;
      toast(e.message || 'Không lưu được phiếu.');
    }
  };
}

/* Hai lần bấm có cùng một phiếu không: so mọi ô trừ lúc làm mẻ, vì ô đó do máy hỏi. THUẦN. */
function xkCungPhieu(a, b) {
  return ['kho', 'ly_do', 'ghi_chu', 'anh', 'dong', 'giay'].every(function (k) { return (a[k] || '') === (b[k] || ''); });
}
function xkXongHuy(r) {
  XK.tabH = XK.giay ? 'giay' : 'xong';
  XK.gio = []; XK.anh = ''; XK.ghiChu = ''; XK.giay = null;
  if (!r.name) {
    toast('Đã ghi nhận tiền huỷ tạm tính, tồn kho giữ nguyên.', 4000);
    return go(scrXkHuyList, true);
  }
  toast('Đã ghi sổ ' + r.name + ', tồn kho đã trừ.');
  go(function () { return scrXkView(r.name); }, true);
}

/* ----- Xuat dieu chuyen noi bo ----- */
async function scrXkCkList() {
  vgbCss();
  frame('Xuất điều chuyển', '<div class="emp"><div class="e1">⏳</div></div>');
  await xkBoot();
  var ds = [];
  try { ds = (await api('vagabond.xuat_kho.ds_phieu', { loai: 'chuyen', gioi_han: 40 })) || []; } catch (e) { }
  var D = {
    cho: ds.filter(function (x) { return x.docstatus === 0; }),
    xong: ds.filter(function (x) { return x.docstatus === 1; }),
    huy: await vxDsHuy('chuyen')
  };
  if (!XK.tabC) XK.tabC = 'xong';
  if (D.cho.length) XK.tabC = 'cho';
  var dem = { cho: D.cho.length, xong: D.xong.length, huy: D.huy.length };
  var TB = [{ k: 'cho', ten: 'Chờ ghi sổ' }, { k: 'xong', ten: 'Đã chuyển' }, { k: 'huy', ten: 'Đã huỷ' }];
  var TAG = { cho: ['c', 'Chờ ghi sổ'], xong: ['d', 'Đã chuyển'], huy: ['x', 'Đã huỷ'] };

  function listHtml() {
    var ls = D[XK.tabC] || [];
    if (!ls.length) {
      return '<div style="text-align:center;color:#98a2b3;padding:40px 20px;font-size:14px">' +
        (XK.tabC === 'cho' ? 'Không có phiếu nào chờ ghi sổ.<br>Bấm nút + để lập phiếu.' :
          XK.tabC === 'xong' ? 'Chưa có phiếu điều chuyển nào.<br>Bấm nút + để lập phiếu.' : 'Không có phiếu bị huỷ trong 30 ngày qua.') + '</div>';
    }
    var c = TAG[XK.tabC], s = '';
    for (var i = 0; i < ls.length; i++) {
      var x = ls[i];
      x.tieu_de = (x.from_warehouse || '') + ' → ' + (x.to_warehouse || '');
      var meta0 = x.so_dong; x.nguoi_tao = x.nguoi_tao || x.name;
      s += vxTheRow(x, '<span class="vxtag ' + c[0] + '">' + h(x.trang_thai || c[1]) + '</span>');
    }
    return s;
  }

  var body = frame('Xuất điều chuyển',
    vxTabsHtml(TB, XK.tabC, dem) + '<div class="vxf" id="vxLst">' + listHtml() + '</div>', {
    fab: 1,
    onFab: function () { ckPhieuMoi(null, '', ''); go(scrXkCkNew); }
  });
  body.onclick = function (e) {
    var tb = e.target.closest('[data-tb]');
    if (tb) {
      XK.tabC = tb.dataset.tb;
      var ts = body.querySelectorAll('[data-tb]');
      for (var i = 0; i < ts.length; i++) ts[i].classList.toggle('on', ts[i].dataset.tb === XK.tabC);
      var el = body.querySelector('#vxLst'); if (el) el.innerHTML = listHtml();
      return;
    }
    var r = e.target.closest('[data-xem]');
    if (r) { var n = r.dataset.xem; go(function () { return scrXkView(n); }); }
  };
}



/* v838 (anh Việt 16/12/2026: "màn điều chuyển nhìn cũng xấu quá, không giống
   giao diện hiện tại"; chọn làm cả A, B, C). Vẽ lại theo nguyên tắc 2b như
   màn Xuất dùng nội bộ: ô chọn dạng thẻ mở sheet có tìm thay cho <select>,
   dòng hàng có ảnh món và nút trừ cộng, vượt tồn viền đỏ tại chỗ, nút chính
   dính đáy. Thêm khối Điền nhanh:
   - B "Điền theo yêu cầu của cửa hàng": gom Phiếu yêu cầu sản xuất của kho
     nhận (hôm nay, ngày mai), phần chưa giao, số theo tồn kho xuất; ghi sổ
     thì nối đúng dòng phiếu yêu cầu (vagabond/chuyen_nhanh.py).
   - C "Món hay chuyển": món đã chuyển từ hai lần giữa đúng cặp kho trong 30
     ngày, số để 0; món để 0 tự bỏ khi ghi sổ.
   - Phiếu yêu cầu điều chuyển chờ giao (như cũ) thành chip. */
var CK_NGAY = [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'mai', ten: 'Ngày mai' }, { k: 'ca_hai', ten: 'Cả hai ngày' }];

function ckTenKho(ds, ten) {
  for (var i = 0; i < (ds || []).length; i++) if (ds[i].name === ten) return ds[i].warehouse_name || ten;
  return shortWh(ten) || ten || '';
}

/* THUẦN: ghép dòng điền nhanh vào giỏ đang soạn. ghiDe=true (theo yêu cầu):
   món đã có thì lấy số mới; false (món hay chuyển): món đã có giữ nguyên số.
   Trả số món thêm mới. */
function ckGhepGio(gio, moi, ghiDe) {
  var them = 0;
  for (var i = 0; i < (moi || []).length; i++) {
    var x = moi[i], co = null;
    for (var j = 0; j < gio.length; j++) if (gio[j].ma === x.ma) { co = gio[j]; break; }
    if (co) {
      if (ghiDe) co.sl = x.sl;
      if (x.ton != null) co.ton = x.ton;
      if (x.anh && !co.anh) co.anh = x.anh;
      if (x.xin != null) co.xin = x.xin;
      continue;
    }
    var d = { ma: x.ma, ten: x.ten, dvt: x.dvt, ton: x.ton, sl: x.sl || 0, anh: x.anh || '', xin: x.xin };
    if (x.may) { d.may = 1; d.slMay = x.slMay; d.can = x.can; }
    gio.push(d);
    them++;
  }
  return them;
}

/* Bắt đầu một phiếu điều chuyển MỚI (Codex #807 vòng 2): xoá giỏ, ghi chú,
   phiếu yêu cầu đang chọn VÀ danh sách phiếu yêu cầu cửa hàng đã nối (ycCh),
   để phiếu mới không nối nhầm yêu cầu của lần trước. khoXuat null = giữ kho
   xuất đang nhớ. Quay lại từ màn chọn hàng hay mở tiếp bản nháp KHÔNG đi qua
   đây nên vẫn giữ ycCh. */
function ckPhieuMoi(khoXuat, khoNhan, yc) {
  XK.gio = []; XK.ghiChu = ''; XK.yc = yc || ''; XK.ycCh = []; XK.mayCho = '';
  if (khoXuat != null) XK.kho = khoXuat;
  if (khoNhan != null) XK.khoNhan = khoNhan;
}

/* THUẦN: món máy tính bếp còn thiếu, thành dòng trong giỏ. slMay để biết người soạn đã sửa số chưa. */
function ckDongMay(ds) {
  return (ds || []).map(function (d) {
    var sl = ckSoSoan(d);
    return { ma: d.ma, ten: d.ten, dvt: d.dvt, ton: d.ton, anh: d.anh || '', sl: sl, may: 1, slMay: sl, can: d.sl };
  });
}
/* THUẦN: giỏ mở lại sau một lúc (bản nháp, quay về từ màn chọn hàng) thì món máy điền theo số mới.
   Món người soạn đã sửa số thì giữ số đó. Trả giỏ mới. */
function ckLamMoiMay(gio, ds) {
  var moi = {};
  ckDongMay(ds).forEach(function (d) { moi[d.ma] = d; });
  return (gio || []).filter(function (d) { return !d.may || moi[d.ma] || d.sl !== d.slMay; }).map(function (d) {
    if (!d.may) return d;
    var m = moi[d.ma];
    /* Bếp không còn chờ món này: giữ số người soạn đã gõ như món tự thêm. */
    if (!m) { d.may = 0; d.can = null; return d; }
    if (d.sl === d.slMay) return m;
    /* Giữ slMay cũ: đó là số máy điền lúc người soạn sửa. Thay bằng số mới thì có lúc trùng số đã gõ,
       lần mở sau tưởng chưa ai sửa (Codex #1189). */
    d.ton = m.ton; d.can = m.can;
    return d;
  });
}

/* THUẦN: dòng gửi lên máy chủ, bỏ món để 0. */
function ckDongGui(gio) {
  return (gio || []).filter(function (d) { return Number(d.sl) > 0; }).map(function (d) { return { ma: d.ma, sl: d.sl }; });
}

/* THUẦN: số điền sẵn khi soạn theo phiếu xin. Không quá tồn; nhiều nơi cùng xin mà không đủ thì theo phần
   máy chia (nơi cần sớm trước); số xin có vẻ nhầm đơn vị thì để 0 cho người soạn hỏi lại. */
function ckSoSoan(d) {
  if (d.nghi) return 0;
  if (d.sl_dien != null) return d.sl_dien;   /* nguyên chai, nguyên bao */
  var n = d.nen_giao != null ? Math.min(d.sl, d.nen_giao) : d.sl;
  return d.ton != null ? Math.max(0, Math.min(n, d.ton)) : n;
}
/* THUẦN: câu báo sau khi điền. */
function ckCauSoan(ds, ten) {
  var nham = ds.filter(function (d) { return d.nghi; }), chia = ds.filter(function (d) { return !d.nghi && d.nen_giao != null; }),
    het = ds.filter(function (d) { return !d.nghi && d.nen_giao == null && d.ton != null && d.ton < d.sl; });
  return 'Đã điền ' + ds.length + ' món theo phiếu ' + ten + '.' +
    (nham.length ? ' ' + nham[0].ten + ': số xin lớn bất thường nên để 0, hỏi lại người xin.' : '') +
    (chia.length ? ' ' + chia.length + ' món nhiều nơi cùng xin mà không đủ, máy chia nơi cần sớm trước.' : '') +
    (het.length ? ' ' + het.length + ' món kho không đủ, điền theo tồn.' : '');
}

async function scrXkCkNew() {
  xktCss();
  if (!XK.kho) { try { XK.kho = localStorage.getItem('vgbKhoXuat') || ''; } catch (e) { } }
  if (!XK.khoNhan) { try { XK.khoNhan = localStorage.getItem('vgbKhoNhanCk') || ''; } catch (e) { } }
  if (!XK.ycCh) XK.ycCh = [];
  if (!XK.ngayYc) XK.ngayYc = 'ca_hai';
  frame('Lập phiếu điều chuyển', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải kho...</div></div>');
  var b;
  try { b = await xkBoot(); }
  catch (e0) { frame('Lập phiếu điều chuyển', xktLoiHtml(errMsg(e0) || 'Không tải được danh sách kho.')); return; }
  var gy = null, ycDc = [], mt = null, dangTai = false;
  var capKho = function () { return XK.kho + '|' + XK.khoNhan; };
  var RONG = 'Chưa có món nào. Dùng Điền nhanh ở trên hoặc bấm Thêm hàng.';

  function khoXuatItems() {
    var g0 = khoGiuCuaToi(), ds = b.kho || [];
    if (g0.length) { var loc = ds.filter(function (x) { return g0.indexOf(x.name) >= 0; }); if (loc.length) ds = loc; }
    return ds.map(function (k) { return { value: k.name, label: k.warehouse_name || k.name, phu: k.name, icon: '🏬' }; });
  }
  function khoNhanItems() {
    return (b.kho || []).filter(function (k) { return k.name !== XK.kho; })
      .map(function (k) { return { value: k.name, label: k.warehouse_name || k.name, phu: k.name, icon: '🏬' }; });
  }

  async function taiGoiY() {
    gy = null; ycDc = []; mt = null;
    if (!XK.kho || !XK.khoNhan) { dangTai = false; return; }
    dangTai = true;
    var cap = capKho();
    var r = await Promise.all([
      api('vagabond.chuyen_nhanh.goi_y', { kho_xuat: XK.kho, kho_nhan: XK.khoNhan }).catch(function () { return null; }),
      api('vagabond.xuat_kho.yeu_cau_cho_chuyen', { kho_xuat: XK.kho }).catch(function () { return []; }),
      api('vagabond.chuyen_nhanh.mon_may_tinh', { kho_xuat: XK.kho, kho_nhan: XK.khoNhan }).catch(function () { return null; })
    ]);
    /* Người soạn vừa đổi kho lần nữa, hoặc đã sang màn khác (giỏ XK.gio dùng chung với Xuất huỷ): bỏ câu trả lời cũ. */
    if (cap !== capKho() || !conMan()) return;
    gy = r[0]; mt = r[2] && r[2].dong ? { dong: r[2].dong, het: r[2].het || [] } : null;
    /* Phiếu máy gửi đã nằm sẵn trong giỏ, không bày thêm thẻ để chọn. */
    ycDc = (r[1] || []).filter(function (x) { return (!x.set_warehouse || x.set_warehouse === XK.khoNhan) && !(x.may && mt && x.name !== XK.yc); });
    dangTai = false;
    if (mt) {
      XK.gio = ckLamMoiMay(XK.gio, mt.dong);
      if (!XK.gio.length && !XK.yc && XK.mayCho !== cap && !daBoMay()) dienMay();
    }
  }

  /* Món máy tính cho bếp: tự nằm sẵn một lần cho mỗi phiếu. Đã bấm Bỏ các món này thì hôm nay thôi, còn nút để lấy lại. */
  function khoaBo() { return new Date().toDateString() + '|' + capKho(); }
  function daBoMay() { try { return localStorage.getItem('vgbCkBoMay') === khoaBo(); } catch (e) { return false; } }
  function dienMay() { XK.mayCho = capKho(); return ckGhepGio(XK.gio, ckDongMay(mt.dong), false); }
  function coMay() { return XK.gio.filter(function (d) { return d.may; }).length; }
  function khoiMay() {
    if (!mt) return '';
    var n = coMay(), con = mt.dong.filter(function (d) { return !XK.gio.some(function (g) { return g.ma === d.ma; }); }).length;
    if (!n && !con && !mt.het.length) return '';
    return '<div id="ckmay" style="font-size:14px;font-weight:700;color:#101828;margin:4px 0 6px">Món hệ thống tính ' + h(ckTenKho(b.kho, XK.khoNhan)) + ' còn thiếu cho kế hoạch sản xuất</div>' +
      (n ? '<div class="vfm">Đã điền sẵn ' + n + ' món ở dưới. Sửa số theo hàng thực giao, món không giao thì bấm dấu X. ' +
        '<span id="ckmaybo" role="button" tabindex="0" data-phim="1" style="color:#b42318;font-weight:700;display:inline-flex;align-items:center;min-height:44px;padding:0 6px">Bỏ các món này</span></div>' : '') +
      (con ? '<button class="vxb o" id="ckmaylay" style="margin-top:0">📋 Điền ' + con + ' món bếp còn thiếu</button>' : '') +
      (mt.het.length ? '<div class="vfm">' + h(ckTenKho(b.kho, XK.kho)) + ' đã hết ' + mt.het.length + ' món bếp cần: ' + h(mt.het.slice(0, 4).join(', ')) + (mt.het.length > 4 ? '...' : '') + '</div>' : '');
  }

  function soYc() { return gy ? ((XK.ngayYc === 'hom_nay' ? 0 : gy.yc_mai || 0) + (XK.ngayYc === 'mai' ? 0 : gy.yc_hom_nay || 0)) : 0; }

  function khoiDienNhanh() {
    if (!XK.kho || !XK.khoNhan) return '';
    var s = '<div class="vf" id="ckdnO"><div class="vfh"><span class="ic">⚡</span><b>Điền nhanh</b></div>';
    if (dangTai) return s + '<div class="vfm">Đang tìm yêu cầu và món hay chuyển...</div></div>';
    if (!gy) s += '<div class="vfm" style="color:#b42318">Chưa đọc được gợi ý điền nhanh. Vẫn thêm hàng tay được.</div>';
    s += khoiMay();
    var coYc = gy && ((gy.yc_hom_nay || 0) + (gy.yc_mai || 0)) > 0;
    if (coYc) {
      var dem = { hom_nay: gy.yc_hom_nay || 0, mai: gy.yc_mai || 0, ca_hai: (gy.yc_hom_nay || 0) + (gy.yc_mai || 0) };
      s += '<div style="font-size:14px;font-weight:700;color:#101828;margin:4px 0 6px">Yêu cầu sản xuất của ' + h(ckTenKho(b.kho, XK.khoNhan)) + '</div>' +
        xktOChipLon('ckng', '📅', 'Ngày cần hàng', CK_NGAY.map(function (n) { return { k: n.k, ten: n.ten + ' · ' + dem[n.k] }; }), XK.ngayYc,
          'Máy cộng phần chưa giao của mọi phiếu yêu cầu, số điền theo tồn ' + ckTenKho(b.kho, XK.kho) + '. Món kho xuất không còn tồn thì không điền.') +
        '<button class="vxb" id="ckdnyc" style="margin-top:0"' + (soYc() ? '' : ' disabled') + '>🧾 Điền theo yêu cầu của cửa hàng (' + soYc() + ' phiếu)</button>';
    }
    if (XK.ycCh.length) {
      s += '<div class="vfm" style="margin-top:8px">Đang nối ' + XK.ycCh.length + ' phiếu yêu cầu. Ghi sổ xong, phần đã giao tự trừ khỏi các phiếu đó. ' +
        '<span id="ckbono" role="button" tabindex="0" data-phim="1" style="color:#b42318;font-weight:700;display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:56px;padding:0 6px">Bỏ nối</span></div>';
    }
    if (ycDc.length) {
      s += '<div style="font-size:14px;font-weight:700;color:#101828;margin:10px 0 6px">Yêu cầu điều chuyển chờ giao</div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:8px">' + ycDc.filter(function (x, i) { return i < (ycDc.length > 8 ? 4 : 8) || x.name === XK.yc; }).map(function (x) {
          var on = XK.yc === x.name;
          return '<button type="button" data-ckyc="' + h(x.name) + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="min-height:44px;padding:0 14px;border-radius:22px;' +
            'border:1px solid ' + (on ? '#0B7C93' : '#d0d5dd') + ';background:' + (on ? '#e6f8fb' : '#fff') + ';font:inherit;font-size:14px;font-weight:' + (on ? 800 : 600) + ';color:#344054">' +
            '#' + h(String(x.name).slice(-4)) + ' · cần ' + h(dmy(x.schedule_date).slice(0, 5)) + (x.so_mon ? (x.mot_phan ? ' · còn ' : ' · ') + x.so_mon + ' món' : '') + '</button>';
        }).join('') + '</div>' +
        (ycDc.length > 8 ? '<div style="margin-top:8px"><button type="button" class="btn gh" data-ckyctim="1" style="min-height:44px;font-size:14px">🔎 Tìm trong ' + ycDc.length + ' phiếu chờ giao</button></div>' : '') +
        '<div class="vfm">Quên chọn phiếu thì máy tự nối món trùng vào phiếu đang chờ trong 14 ngày.</div>';
    }
    if (gy && gy.hay_chuyen) {
      s += '<button class="vxb o" id="ckdnhc" style="margin-top:10px">⭐ Thêm ' + gy.hay_chuyen + ' món hay chuyển (số để 0)</button>';
    }
    if (gy && !coYc && !ycDc.length && !gy.hay_chuyen && !khoiMay()) {
      s += '<div class="vfm">Kho nhận chưa có yêu cầu cho hôm nay, ngày mai và 30 ngày qua chưa có món nào chuyển từ hai lần giữa hai kho này. ' +
        'Bấm Thêm hàng để chọn món. Cửa hàng lập Phiếu yêu cầu sản xuất thì lần sau máy điền sẵn.</div>';
    }
    return s + '</div>';
  }

  function tomTatGio() {
    var co = XK.gio.filter(function (d) { return Number(d.sl) > 0; }).length, khong = XK.gio.length - co;
    var qua = XK.gio.filter(function (d) { return d.ton != null && Number(d.sl) > Number(d.ton) + 1e-9; }).length;
    if (!XK.gio.length) return '';
    var may = XK.gio.filter(function (d) { return d.may && Number(d.sl) > 0; }).length;
    return co + ' món có số' + (may ? ', trong đó ' + may + ' món hệ thống điền sẵn' : '') + (khong ? ', ' + khong + ' món để 0 sẽ tự bỏ khi ghi sổ' : '') +
      (qua ? '. <b style="color:#b42318">' + qua + ' món vượt tồn</b>' : '');
  }

  function ve() {
    var gx = XK.kho ? { ten: ckTenKho(b.kho, XK.kho), phu: 'Nhớ theo lần chọn trước', ic: '📤' } : null;
    var gn = XK.khoNhan ? { ten: ckTenKho(b.kho, XK.khoNhan), phu: 'Hàng ghi sổ vào kho này', ic: '📥' } : null;
    return '<div class="vxf">' +
      xktOChon('ckxuat', '📤', 'Kho xuất', gx, { batBuoc: 1, nhac: 'Chạm để chọn kho xuất' }) +
      xktOChon('cknhan', '📥', 'Kho nhận', gn, { batBuoc: 1, nhac: 'Chạm để chọn kho nhận' }) +
      khoiDienNhanh() +
      '<div class="vf" id="ckgioO"><div class="vfh"><span class="ic">📦</span><b>Hàng chuyển</b><span class="bat">Bắt buộc</span></div>' +
      '<div id="vxDong">' + xktDongHtml(XK.gio, { khoaTon: 1, rong: RONG }) + '</div>' +
      '<div class="vfm" id="cktom">' + tomTatGio() + '</div>' +
      '<button class="vxb o" id="vxThem" style="margin-top:8px">+ Thêm hàng</button></div>' +
      '<div class="vf"><div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div>' +
      '<input class="vfi" id="vxGc" placeholder="Ví dụ: bánh cho ca sáng" value="' + h(XK.ghiChu || '') + '"></div>' +
      xktNutChinh('vxLuu', 'Ghi sổ phiếu chuyển', 'Ghi sổ xong hàng đã nằm ở kho nhận. Kho nhận vẫn đếm lại khi nhận.') +
      '</div>';
  }

  var body = frame('Lập phiếu điều chuyển', ve());

  function conMan() { return body === document.getElementById('vgbBody') && !!body.querySelector('#ckgioO'); }
  function veLai() {
    if (!conMan()) return;
    /* Thân màn chỉ có khối .vxf (frame nhận đúng ve()), vẽ lại cả thân. */
    body.innerHTML = ve();
    noi();
  }
  function sauDoi() { var t = body.querySelector('#cktom'); if (t) t.innerHTML = tomTatGio(); }

  async function doiKhoXuat(k) {
    if (XK.kho && k !== XK.kho && XK.gio.length) { var tay = XK.gio.length > coMay(); XK.gio = []; if (tay) toast('Đổi kho xuất nên phải chọn lại hàng.'); }
    if (k !== XK.kho) { XK.yc = ''; XK.ycCh = []; }
    XK.kho = k;
    if (XK.khoNhan === k) XK.khoNhan = '';
    try { localStorage.setItem('vgbKhoXuat', XK.kho); } catch (e) { }
    dangTai = true; veLai(); await taiGoiY(); veLai();
  }
  async function doiKhoNhan(k) {
    if (k !== XK.khoNhan && (XK.yc || XK.ycCh.length)) { XK.yc = ''; XK.ycCh = []; toast('Đổi kho nhận nên đã bỏ nối phiếu yêu cầu.'); }
    /* Món điền sẵn là của bếp cũ, không mang sang kho nhận khác. */
    if (k !== XK.khoNhan) XK.gio = XK.gio.filter(function (d) { return !d.may; });
    XK.khoNhan = k;
    try { localStorage.setItem('vgbKhoNhanCk', XK.khoNhan); } catch (e) { }
    dangTai = true; veLai(); await taiGoiY(); veLai();
  }

  async function dienYeuCau() {
    busy(1);
    try {
      var r = await api('vagabond.chuyen_nhanh.dien_yeu_cau', { kho_xuat: XK.kho, kho_nhan: XK.khoNhan, ngay: XK.ngayYc });
      busy(0);
      if (!(r.dong || []).length) {
        toast(r.bo && r.bo.length ? 'Các món cửa hàng xin chưa có tồn ở ' + ckTenKho(b.kho, XK.kho) + ' (' + r.bo.length + ' món).' : 'Các phiếu yêu cầu đã giao đủ.', 5000);
        return;
      }
      var them = ckGhepGio(XK.gio, r.dong, true);
      XK.ycCh = r.phieu || [];
      veLai();
      toast('Đã điền ' + r.dong.length + ' món theo ' + XK.ycCh.length + ' phiếu yêu cầu' + (them < r.dong.length ? ' (' + (r.dong.length - them) + ' món đã có thì lấy số mới)' : '') +
        (r.bo && r.bo.length ? '. ' + r.bo.length + ' món chưa có tồn ở kho xuất nên không điền' : '') + '.', 6000);
    } catch (e) { busy(0); toast(errMsg(e) || 'Không điền được theo yêu cầu.'); }
  }
  async function dienHayChuyen() {
    busy(1);
    try {
      var r = await api('vagabond.chuyen_nhanh.dien_hay_chuyen', { kho_xuat: XK.kho, kho_nhan: XK.khoNhan });
      busy(0);
      var them = ckGhepGio(XK.gio, r.dong || [], false);
      veLai();
      toast(them ? 'Đã thêm ' + them + ' món hay chuyển, số để 0. Gõ số món cần chuyển.' : 'Các món hay chuyển đã có trong phiếu.', 4500);
    } catch (e) { busy(0); toast(errMsg(e) || 'Không tải được món hay chuyển.'); }
  }
  async function timYcDc() {
    var ten = await hoiChon('Chọn phiếu yêu cầu', 'Gõ số phiếu, ngày cần hoặc tên người xin.', ycDc.map(function (x) {
      return { k: x.name, nhan: '#' + String(x.name).slice(-4) + ' · cần ' + dmy(x.schedule_date),
        mo_ta: x.name + (x.nguoi ? ' · ' + x.nguoi : '') + (x.so_mon ? (x.mot_phan ? ' · còn ' : ' · ') + x.so_mon + ' món' : '') };
    }), XK.yc);
    if (ten && ten !== XK.yc) return napYcDc(ten);
  }
  async function chonYcDc(ten) {
    if (XK.yc === ten) { XK.yc = ''; veLai(); return; }
    return napYcDc(ten);
  }
  async function napYcDc(ten) {
    busy(1);
    try {
      var ct = await api('vagabond.xuat_kho.dong_cua_yeu_cau', { name: ten });
      busy(0);
      XK.yc = ten;
      ckGhepGio(XK.gio, (ct.dong || []).map(function (d) { return { ma: d.ma, ten: d.ten, dvt: d.dvt, ton: d.ton != null ? d.ton : d.sl, sl: ckSoSoan(d) }; }), true);
      veLai();
      toast(ckCauSoan(ct.dong || [], ten), 6000);
    } catch (e) { busy(0); toast(errMsg(e) || 'Không đọc được phiếu yêu cầu.'); }
  }

  function noi() {
    xktNoiSuKien(body, XK.gio, { khoaTon: 1, rong: RONG }, sauDoi);
    body.querySelector('#ckxuat').onclick = function () {
      xktSheetTim('Chọn kho xuất', khoXuatItems(), XK.kho, function (it) { doiKhoXuat(it.value); });
    };
    body.querySelector('#cknhan').onclick = function () {
      if (!XK.kho) { toast('Chọn kho xuất trước đã.'); xktBaoThieu(body, [['ckxuat', 1]]); return; }
      xktSheetTim('Chọn kho nhận', khoNhanItems(), XK.khoNhan, function (it) { doiKhoNhan(it.value); });
    };
    var gc = body.querySelector('#vxGc'); gc.oninput = function () { XK.ghiChu = this.value; };
    var y = body.querySelector('#ckdnyc'); if (y) y.onclick = dienYeuCau;
    var hc = body.querySelector('#ckdnhc'); if (hc) hc.onclick = dienHayChuyen;
    var ml = body.querySelector('#ckmaylay'); if (ml) ml.onclick = function () {
      try { localStorage.removeItem('vgbCkBoMay'); } catch (e) { }
      dienMay(); veLai();
    };
    var mb = body.querySelector('#ckmaybo'); if (mb) mb.onclick = function () {
      XK.gio = XK.gio.filter(function (d) { return !d.may; });
      try { localStorage.setItem('vgbCkBoMay', khoaBo()); } catch (e) { }
      veLai();
    };
    var bn = body.querySelector('#ckbono'); if (bn) bn.onclick = function () { XK.ycCh = []; veLai(); toast('Đã bỏ nối phiếu yêu cầu. Các dòng vẫn giữ nguyên.'); };
    body.querySelector('#vxThem').onclick = function () {
      if (!XK.kho) { toast('Chọn kho xuất trước đã.'); xktBaoThieu(body, [['ckxuat', 1]]); return; }
      var kho = XK.kho;
      go(function () { return scrXkChonHang(kho, scrXkCkNew); });
    };
    body.querySelector('#vxLuu').onclick = luu;
  }

  body.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-ckng]'))) { XK.ngayYc = t.getAttribute('data-ckng'); return veLai(); }
    if (e.target.closest('[data-ckyctim]')) return timYcDc();
    if ((t = e.target.closest('[data-ckyc]'))) return chonYcDc(t.getAttribute('data-ckyc'));
  };

  async function luu() {
    if (xktBaoThieu(body, [['ckxuat', !XK.kho], ['cknhan', !XK.khoNhan], ['ckgio', !ckDongGui(XK.gio).length]])) {
      toast(!XK.kho ? 'Chưa chọn kho xuất.' : (!XK.khoNhan ? 'Chưa chọn kho nhận.' : 'Chưa có món nào có số lượng.'));
      return;
    }
    if (XK.kho === XK.khoNhan) { toast('Kho xuất và kho nhận trùng nhau.'); return; }
    var qua = XK.gio.filter(function (d) { return d.ton != null && Number(d.sl) > Number(d.ton) + 1e-9; });
    if (qua.length) { toast('Có ' + qua.length + ' món vượt tồn, sửa số lượng trước.'); return; }
    var nut = this;
    nut.disabled = true;
    try {
      var r = await api('vagabond.xuat_kho.luu_dieu_chuyen', {
        kho_xuat: XK.kho, kho_nhan: XK.khoNhan, ghi_chu: XK.ghiChu, yeu_cau: XK.yc,
        yeu_cau_ch: XK.ycCh.length ? JSON.stringify(XK.ycCh) : '',
        dong: JSON.stringify(ckDongGui(XK.gio))
      });
      XK.gio = []; XK.ghiChu = ''; XK.yc = ''; XK.ycCh = []; XK.mayCho = ''; XK.tabC = 'xong';
      toast('✓ Đã ghi sổ ' + r.name + '. ' + ((r.noi || []).length ? 'Máy đã trừ vào phiếu xin ' + r.noi.join(', ') + '.' : 'Phiếu nằm ở tab Đã chuyển.'), 5000);
      go(function () { return scrXkView(r.name); }, true);
    } catch (e) {
      nut.disabled = false;
      toast(errMsg(e) || 'Không ghi sổ được.');
    }
  }

  noi();
  if (XK.kho && XK.khoNhan) { dangTai = true; veLai(); await taiGoiY(); veLai(); }
  /* Codex #807: mở từ nút Soạn hàng (kho xuất) của phiếu yêu cầu thì XK.yc đã
     chọn sẵn, giỏ rỗng: tự điền dòng của phiếu như màn cũ. */
  if (XK.yc && !XK.gio.length) await napYcDc(XK.yc);
}

/* ----- Xem mot phieu xuat ----- */
async function scrXkView(name) {
  vgbCss();
  frame('Phiếu xuất', '<div class="emp"><div class="e1">⏳</div></div>');
  var d = await api('vagabond.xuat_kho.chi_tiet', { name: name });
  var laHuy = d.loai === 'Material Issue';
  var rows = '', gocTruoc = '';
  for (var i = 0; i < d.dong.length; i++) {
    var x = d.dong[i];
    if (x.goc && x.goc !== gocTruoc) {
      var bt = (d.btp || {})[x.goc] || {};
      rows += '<div style="font-size:14px;font-weight:700;color:#b45309;padding:12px 2px 4px">' + h(bt.ten || x.goc) + ' ' + vxSo(x.goc_sl) + ' ' + h(bt.dvt || '') + ', tách ra nguyên liệu:</div>';
    }
    gocTruoc = x.goc || '';
    rows += '<div class="vxr"><div class="t"><b>' + h(x.ten || x.ma) + '</b>' +
      '<i>' + h(x.ma) + (x.tien ? ' · ' + vxSo(x.tien) + 'đ' : '') + '</i></div>' +
      '<span style="font-weight:700">' + vxSo(x.sl) + ' ' + h(x.dvt || '') + '</span></div>';
  }
  var nut = '';
  if (d.docstatus === 1 && !laHuy && d.kho_nhan && (!khoGiuCuaToi().length || laKhoCuaToi(d.kho_nhan))) {
    nut += '<button class="vxb o" id="vxHuyTiep">🗑️ Xuất huỷ hàng này tại ' + h(shortWh(d.kho_nhan)) + '</button>';
  }
  if (d.docstatus === 0 && d.vgb_huy) {
    /* Phieu da bo: khong ghi so duoc nua, nhung van con nguyen de truy. */
    nut += '<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:11px 13px;margin-top:10px">' +
      '<b style="color:#991b1b;font-size:14px">🚫 Phiếu này đã bỏ</b>' +
      '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.6;margin-top:3px">Lý do: ' +
      h(d.vgb_huy_ly_do || 'không ghi') + (d.vgb_huy_boi ? ' - ' + h(d.vgb_huy_boi) : '') +
      '<br>Phiếu vẫn nằm nguyên trong hệ thống, chỉ không ghi sổ được nữa.</div></div>';
  } else if (d.docstatus === 0) {
    if (d.duoc_duyet) nut += '<button class="vxb" id="vxGhi">Ghi sổ phiếu này</button>';
    if (d.la_cua_toi || d.duoc_duyet) nut += '<button class="vxb o" id="vxXoa">🚫 Bỏ phiếu này</button>';
    if (!d.duoc_duyet) {
      nut += '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:10px">' +
        'Phiếu đang chờ quản lý kho ghi sổ.</div>';
    }
  }
  var body = frame(laHuy ? 'Phiếu xuất huỷ' : 'Phiếu điều chuyển',
    '<div class="vxf">' +
    '<div class="vxr"><div class="t"><b>' + h(d.name) + '</b>' +
    '<i>' + h(d.ngay) + ' · ' + h(d.nguoi_tao) + '</i></div>' +
    '<span class="vxtag ' + (d.docstatus === 0 ? 'c' : 'd') + '">' + h(d.trang_thai) + '</span></div>' +
    '<div class="vxl">' + (laHuy ? 'Kho xuất' : 'Chuyển kho') + '</div>' +
    '<div class="vxr"><div class="t"><b>' + h(d.kho_xuat || '') +
    (d.kho_nhan ? ' → ' + h(d.kho_nhan) : '') + '</b></div></div>' +
    (d.ly_do ? '<div class="vxl">Lý do huỷ</div><div class="vxr"><div class="t"><b>' +
      h(d.ly_do) + '</b></div></div>' : '') +
    (d.ghi_chu ? '<div class="vxl">Ghi chú</div><div class="vxr"><div class="t"><b>' +
      h(d.ghi_chu) + '</b></div></div>' : '') +
    /* Nút X ở góc ảnh (anh Việt 24/08/2026). Chỉ bày khi phiếu CHƯA ghi sổ
       và chưa bị bỏ: ghi sổ rồi thì tồn kho đã trừ thật và tấm ảnh là căn cứ
       của lần trừ đó. Máy chủ chặn lại lần nữa. */
    (d.anh ? '<div class="vxl">Ảnh chứng minh</div>' +
      '<div style="position:relative;padding-top:6px">' +
      '<img src="' + h(d.anh) + '" style="width:100%;border-radius:12px;display:block">' +
      (d.docstatus === 0 && !d.vgb_huy
        ? '<span class="xo" id="vxGoAnh" title="Gỡ ảnh này" ' +
          'style="position:absolute;top:-1px;right:-7px">✕</span>' : '') +
      '</div>' : '') +
    '<div class="vxl">Hàng trong phiếu (' + d.dong.length + ' món)</div>' + rows +
    (d.tong_tien ? '<div style="text-align:right;font-weight:700;margin-top:8px">Giá trị: ' +
      vxSo(d.tong_tien) + 'đ</div>' : '') +
    ((d.chua_tru || []).length ? '<div class="vxl">Phần không trừ kho</div>' + d.chua_tru.map(function (c) {
      return '<div class="vxr"><div class="t"><b>' + h(c.ten || c.ma) + '</b><i>' + (c.ly_do === 'dem' ? 'Đã nằm trong lần kiểm kê' : 'Kho không đủ') + '</i></div>' +
        '<span style="font-weight:700">' + vxSo(c.sl) + ' ' + h(c.dvt || '') + '</span></div>';
    }).join('') : '') +
    nut + '</div>');

  var ga = body.querySelector('#vxGoAnh');
  if (ga) ga.onclick = async function () {
    if (!await xacNhan('Gỡ ảnh chứng minh khỏi phiếu ' + d.name + '?\n\n' +
      'Tệp vẫn còn trên máy chủ, chỉ bỏ khỏi phiếu này. Chụp lại rồi đính vào ' +
      'trước khi ghi sổ.', 'Gỡ ảnh', 'Gỡ')) return;
    busy(true);
    try {
      await api('vagabond.xuat_kho.go_anh_xuat_huy', { name: d.name });
      busy(false);
      toast('Đã gỡ ảnh', 2800);
      go(function () { return scrXkView(d.name); }, true);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không gỡ được ảnh'); }
  };

  var hu = body.querySelector('#vxHuyTiep');
  if (hu) hu.onclick = function () {
    XK.kho = d.kho_nhan; XK.lyDo = ''; XK.anh = ''; XK.giay = null; XK.ghiChu = 'Hàng nhận từ phiếu ' + d.name + ' không bán được';
    XK.gio = (d.dong || []).map(function (x) { return { ma: x.ma, ten: x.ten, dvt: x.dvt, ton: x.sl, sl: x.sl }; });
    go(scrXkHuyNew);
  };
  var g = body.querySelector('#vxGhi');
  if (g) g.onclick = async function () {
    this.disabled = true;
    try {
      var gs = await api('vagabond.xuat_kho.ghi_so_xuat_huy', { name: name, bo_mon_da_dem: 0 });
      if (gs && gs.hoi) {
        /* Món đã kiểm kê sau lúc lập phiếu: số đếm đã không còn phần bỏ đi. */
        if (!await confirmSheet(gs.het ? 'Cả phiếu đã nằm trong kiểm kê' : 'Có món đã kiểm kê sau khi lập phiếu',
          gs.mon.join('\n') + '\n\nSố đếm đã không còn phần hàng bỏ này, trừ nữa là trừ hai lần. ' +
          (gs.het ? 'Bấm Đóng phiếu: phiếu được đóng, tồn kho giữ nguyên.' : 'Bấm Ghi sổ phần còn lại: máy chỉ trừ các món chưa kiểm kê.'),
          gs.het ? 'Đóng phiếu' : 'Ghi sổ phần còn lại')) { this.disabled = false; return; }
        gs = await api('vagabond.xuat_kho.ghi_so_xuat_huy', { name: name, bo_mon_da_dem: 1 });
      }
      toast(gs && gs.trang_thai === 'Đã bỏ' ? 'Đã đóng phiếu, tồn kho giữ nguyên theo số kiểm kê.' : 'Đã ghi sổ, tồn kho đã trừ.');
      go(function () { return scrXkView(name); }, true);
    } catch (e) {
      this.disabled = false;
      toast(e.message || 'Không ghi sổ được.');
    }
  };
  var x = body.querySelector('#vxXoa');
  if (x) x.onclick = async function () {
    /* Khong con xoa phieu nua (anh Viet 11/08/2026): phieu kho cung la
       chung tu. Danh dau da bo, phieu van nam lai de con truy. */
    var ly_do = await promptSheet('Vì sao bỏ phiếu này?', 'Lập nhầm, sai kho, sai số lượng...');
    if (ly_do === null) return;
    if (!ly_do) return toast('Phải ghi lý do thì sau này còn biết vì sao.', 4000);
    this.disabled = true;
    try {
      await api('vagabond.xuat_kho.xoa_ban_nhap', { name: name, ly_do: ly_do });
      toast('Đã bỏ phiếu. Phiếu vẫn còn trong danh sách, đánh dấu đã bỏ.', 4000);
      back();
    } catch (e) {
      this.disabled = false;
      toast(e.message || 'Không bỏ được.');
    }
  };
}

/* Nen anh truoc khi tai len: canh dai toi da 1600px, JPEG 72% - anh dien thoai 5MB con ~300KB */
async function vxNenAnh(f) {
  if (!/^image\//.test(f.type || '')) return f;
  var url = '';
  try {
    url = URL.createObjectURL(f);
    var img = await new Promise(function (res, rej) {
      var i = new Image();
      i.onload = function () { res(i); };
      i.onerror = function () { rej(new Error('anh loi')); };
      i.src = url;
    });
    var MAX = 1600, w = img.naturalWidth, hh = img.naturalHeight;
    if (!w || !hh) return f;
    if (w > MAX || hh > MAX) { var ty = Math.min(MAX / w, MAX / hh); w = Math.round(w * ty); hh = Math.round(hh * ty); }
    var cv = document.createElement('canvas');
    cv.width = w; cv.height = hh;
    cv.getContext('2d').drawImage(img, 0, 0, w, hh);
    var blob = await new Promise(function (res) { cv.toBlob(res, 'image/jpeg', 0.72); });
    if (!blob || blob.size >= f.size) return f;
    var ten = (f.name || 'anh').replace(/\.[a-zA-Z0-9]+$/, '') + '.jpg';
    return new File([blob], ten, { type: 'image/jpeg' });
  } catch (e) { return f; }
  finally { try { if (url) URL.revokeObjectURL(url); } catch (e2) { } }
}
async function vxUpAnh(f) {
  f = await vxNenAnh(f);
  function ban() {
    var fd = new FormData();
    fd.append('file', f, f.name);
    fd.append('is_private', '0');
    fd.append('folder', 'Home');
    return fetch('/api/method/upload_file', {
      method: 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: { 'X-Frappe-CSRF-Token': csrfTok() },
      body: fd
    });
  }
  var r = await ban();
  if (r.status === 400 || r.status === 403) {
    if (await refreshCsrf()) r = await ban();
  }
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (!r.ok || !j.message || !j.message.file_url) throw new Error('máy chủ không nhận ảnh (mã ' + r.status + ')');
  return j.message.file_url;
}

/* ---------- 6. Danh sach chung tu ---------- */
var mrFilter = { status: 'Tất cả', q: '' };
function bepWhFg(v) {
  var lw = String(v || '').toLowerCase();
  var k = lw.indexOf('baker') >= 0 ? 'baker' : (lw.indexOf('lab') >= 0 ? 'lab' : (lw.indexOf('pastry') >= 0 ? 'pastry' : ''));
  if (!k) return '';
  return whFind(k, 'thành phẩm') || whFind(k) || '';
}
function canGiaoBep(d, dlv) {
  if (!d || d.docstatus !== 1) return false;
  if (d.material_request_type !== 'Manufacture') return false;
  if (mrChup(d)) return false; /* v1073: Marketing tới bếp nhận, ra kho bằng phiếu xuất dùng. */
  if (d.status === 'Stopped' || d.status === 'Cancelled') return false;
  if (!d.set_warehouse) return false;
  if (!bepWhFg(d.custom_bep_nhan)) return false;
  return (d.items || []).some(function (it) {
    var con = (it.stock_qty || (it.qty || 0) * (it.conversion_factor || 1)) - ((dlv || {})[it.name] || 0);
    return con > 0.0001;
  });
}
function bepMau(v) {
  var C = { 'Bếp Pastry': ['#fce7f3', '#9d174d'], 'Bếp Baker': ['#fef3c7', '#92400e'], 'Bếp Lab': ['#dbeafe', '#1e40af'], 'Cả hai bếp': ['#ede9fe', '#5b21b6'] };
  return C[v] || ['#e5e7eb', '#4b5563'];
}
function bepBadge(v) {
  var c = bepMau(v), t = v || 'Chưa rõ bếp';
  return '<span style="display:inline-block;margin-left:6px;padding:1px 7px;border-radius:9px;font-size:11px;font-weight:700;vertical-align:middle;background:' + c[0] + ';color:' + c[1] + '">' + h(t) + '</span>';
}
var BEPS = ['Tất cả', 'Bếp Pastry', 'Bếp Baker', 'Bếp Lab', 'Cả hai bếp', 'Chưa rõ bếp'];

/* v1073: link tin Zalo "Bánh chụp hình đã xong" mở thẳng phiếu (/phieu-yeu-cau-san-xuat?mo=<mã>), một lần. */
var MR_MO = null;
try { MR_MO = vgbMoTuDiaChi(location.search, location.pathname, '/phieu-yeu-cau-san-xuat'); } catch (eMrMo) { MR_MO = null; }

async function scrMRList(T) {
  if (MR_MO && T.key === 'Manufacture') {
    var moMr = MR_MO; MR_MO = null;
    return go(function () { return scrMRView(moMr, T); });
  }
  var body = frame(T.title, '<div class="emp"><div class="e1">⏳</div></div>', { fab: true, onFab: function () { startDraft(T); } });
  var f = { material_request_type: T.key };
  var docs = await getList('Material Request', {
    fields: ['name', 'transaction_date', 'schedule_date', 'status', 'docstatus', 'set_warehouse', 'set_from_warehouse', 'owner', 'title', 'custom_bep_nhan', 'trang_thai_bep'].concat(T.key === 'Manufacture' ? ['vgb_muc_dich'] : []),
    filters: f, limit_page_length: 60, order_by: 'creation desc'
  });
  /* v1172: phiếu điều chuyển còn mở mà cũ hơn 60 phiếu mới nhất vẫn phải thấy, không thì kho không biết còn nợ ai. */
  if (T.key === 'Material Transfer' && docs.length >= 60) {
    var coRoi = {};
    docs.forEach(function (x) { coRoi[x.name] = 1; });
    docs = docs.concat((await getList('Material Request', {
      fields: ['name', 'transaction_date', 'schedule_date', 'status', 'docstatus', 'set_warehouse', 'set_from_warehouse', 'owner', 'title', 'custom_bep_nhan', 'trang_thai_bep'],
      filters: { material_request_type: T.key, docstatus: 1, status: ['in', ['Pending', 'Partially Ordered', 'Partially Received']] }, limit_page_length: 0, order_by: 'creation desc'
    })).filter(function (x) { return !coRoi[x.name]; }));
  }
  /* v930 (anh Việt 21/12 trên canvas "hiển thị luôn bên màn YCSX để đỡ phải xem 2 màn"): đơn event
     chưa qua, chưa huỷ hiện ngay trong danh sách phiếu yêu cầu sản xuất, chip Event để lọc riêng. */
  var evs = T.key === 'Manufacture' ? await mrEvent() : [];
  var STATS = T.key === 'Manufacture'
    ? ['Tất cả', 'Event', 'Draft', 'Chưa làm', 'Đang làm', 'Đã xong', 'Cancelled']
    : ['Tất cả', 'Draft', 'Pending', 'Partially Ordered', 'Partially Received', 'Ordered', 'Transferred', 'Received', 'Stopped', 'Cancelled'];
  function stKey(d) {
    if (T.key !== 'Manufacture') return d.status;
    if (d.docstatus === 0) return 'Draft';
    if (d.status === 'Cancelled') return 'Cancelled';
    return d.trang_thai_bep || 'Chưa làm';
  }
  function drawList() {
    var q = mrFilter.q.toLowerCase();
    var rows = docs.filter(function (d) {
      if (!locQua(mrFilter.status, function (s) { return s === 'Tất cả' || stKey(d) === s; })) return false;
      if (T.key === 'Manufacture' && !locQua(mrFilter.bep, function (s) { return s === 'Tất cả' || (d.custom_bep_nhan || 'Chưa rõ bếp') === s; })) return false;
      if (q && !vgbKhop([d.name, d.title], q)) return false; /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
      return true;
    });
    /* Đơn event không gán bếp nào: chọn bếp thì ẩn, loại trừ bếp thì vẫn còn (Codex #1164). */
    var hienEv = T.key === 'Manufacture' && locQua(mrFilter.status, function (s) { return s === 'Tất cả' || s === 'Event'; }) && (mrFilter.bep === 'Tất cả' || locKhop(mrFilter.bep, ''));
    var evRows = hienEv ? evs.filter(function (r) { return !q || vgbKhop([r.ma, r.ten, r.ten_khach, r.mon_tom_tat], q); }) : [];
    if (mrFilter.status === 'Event') rows = [];
    var chips = STATS.map(function (s) {
      var c = s === 'Tất cả' ? docs.length + evs.length : (s === 'Event' ? evs.length : docs.filter(function (d) { return stKey(d) === s; }).length);
      if (s !== 'Tất cả' && !c) return '';
      return '<div class="chip' + (mrFilter.status === s ? ' on' : '') + '" data-s="' + h(s) + '">' + h(vnSt(s)) + ' ' + c + '</div>';
    }).join('');
    var lst = (rows.length || evRows.length) ? '<div class="lst">' + evRows.map(mrDongEvent).join('') + rows.map(function (d) {
      var k = stKey(d);
      var cls = k === 'Cancelled' ? 'r' : (k === 'Draft' ? 'w' : ((k === 'Pending' || k === 'Chưa làm') ? 'b' : ((k === 'Đang làm') ? 'w' : 'g')));
      return '<div class="li" data-n="' + h(d.name) + '"><div class="lt">' +
        '<div class="l1">' + h(d.name) + (T.key === 'Manufacture' ? bepBadge(d.custom_bep_nhan) : '') + (mrChup(d) ? mrChupNhan() : '') + '</div>' +
        '<div class="l2">' + dmy(d.transaction_date) + ' &middot; cần ' + dmy(d.schedule_date) +
        (d.set_warehouse ? ' &middot; ' + h(shortWh(d.set_warehouse)) : '') + '</div></div>' +
        '<span class="st ' + cls + '">' + h(vnSt(k)) + '</span></div>';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">📄</div><div class="e2">Không có chứng từ nào</div></div>';
    var bchips = T.key !== 'Manufacture' ? '' : '<div class="chips">' + BEPS.map(function (s) {
      var n = s === 'Tất cả' ? docs.length : docs.filter(function (d) { return (d.custom_bep_nhan || 'Chưa rõ bếp') === s; }).length;
      if (s !== 'Tất cả' && !n) return '';
      var cl = bepMau(s === 'Chưa rõ bếp' ? '' : s);
      var on = (mrFilter.bep || 'Tất cả') === s;
      return '<div class="chip' + (on ? ' on' : '') + '" data-bp="' + h(s) + '"' + (on ? '' : ' style="background:' + cl[0] + ';color:' + cl[1] + '"') + '>' + h(s) + ' <span>' + n + '</span></div>';
    }).join('') + '</div>';
    var b2 = frame(T.title, locGonThe([{ ten: 'Trạng thái', tap: mrFilter.status === 'Tất cả' ? '' : mrFilter.status, html: '<div class="chips">' + chips + '</div>' }, { ten: 'Bếp', tap: mrFilter.bep === 'Tất cả' ? '' : mrFilter.bep, html: bchips }]) +
      srchBox('mrq', 'Nhập mã chứng từ', mrFilter.q, true) + lst,
      { fab: true, onFab: function () { startDraft(T); } });
    b2.querySelector('#mrq').oninput = function (e) { mrFilter.q = e.target.value; drawList(); };
    document.getElementById('mrqscan').onclick = async function () {
      var code = await scanBarcode();
      if (code) { mrFilter.q = code; drawList(); }
    };
    b2.onclick = function (e) {
      var c = e.target.closest('[data-s]'); if (c) { mrFilter.status = c.dataset.s; return drawList(); }
      var cb = e.target.closest('[data-bp]'); if (cb) { mrFilter.bep = cb.dataset.bp; return drawList(); }
      var ev = e.target.closest('[data-evxem]'); if (ev) { var n = ev.getAttribute('data-evxem'); return go(function () { return scrEvXem(n); }); }
      var r = e.target.closest('[data-n]'); if (r) go(function () { return scrMRView(r.dataset.n, T); });
    };
  }
  mrFilter.q = ''; mrFilter.bep = 'Tất cả'; drawList();
}

/* Đơn event còn phải làm (chưa qua, chưa huỷ), gần nhất trước. Lỗi đọc (vai không xem đơn event)
   thì danh sách phiếu vẫn lên như cũ. */
async function mrEvent() {
  var kq;
  try { kq = await api('vagabond.don_event.danh_sach', {}); } catch (e) { return []; }
  return mrEventCon(kq && kq.rows, kq && kq.hom_nay);
}
/* THUẦN. */
function mrEventCon(rows, homNay) {
  /* Lọc ngày riêng với trạng thái: đơn đã qua ngày mà còn xin đổi vẫn không phải việc phải làm (Codex #918). */
  var hn = homNay || today();
  return (rows || []).filter(function (r) { return r.tt !== 'da_qua' && r.tt !== 'huy' && String(r.ngay || '').slice(0, 10) >= hn; })
    .sort(function (a, b) { return String(a.ngay || '').localeCompare(String(b.ngay || '')) || String(a.gio || '').localeCompare(String(b.gio || '')); });
}
function mrDongEvent(r) {
  var mau = r.tt === 'xin_doi' ? 'r' : (r.tt === 'bep_chua_xem' ? 'w' : 'g');
  var nhan = r.tt === 'xin_doi' ? 'Khách xin đổi' : (r.tt === 'bep_chua_xem' ? 'Đổi bản ' + r.ban_so : 'Sắp tới');
  return '<div class="li" data-evxem="' + h(r.name) + '" role="button" tabindex="0" data-phim="1"><div class="lt">' +
    '<div class="l1">' + h(r.ten) + ' <span style="display:inline-block;margin-left:6px;padding:1px 7px;border-radius:9px;font-size:12px;font-weight:700;vertical-align:middle;background:#ede9fe;color:#5b21b6">Event</span></div>' +
    '<div class="l2">' + h(r.ma) + ' &middot; cần ' + dmy(r.ngay) + (r.gio ? ' ' + h(r.gio) : '') + (r.so_khach ? ' &middot; ' + h(r.so_khach) + ' khách' : '') + '</div>' +
    (r.mon_tom_tat ? '<div class="l2">' + h(r.mon_tom_tat) + '</div>' : '') + '</div>' +
    '<span class="st ' + mau + '">' + h(nhan) + '</span></div>';
}

/* So nguoi go tay vao o so luong: nhan ca dau phay thap phan (7,5). Rong
   hay khong phai so thi tra NaN de man hinh bao dung dong. */
function soGoTay(v) {
  var s = String(v == null ? '' : v).replace(/\s+/g, '');
  if (!s) return NaN;
  if (s.indexOf(',') >= 0 && s.indexOf('.') >= 0) s = s.replace(/\./g, '');
  s = s.replace(',', '.');
  var n = Number(s);
  return isFinite(n) ? n : NaN;
}

/* Ap so nguoi go len phieu yeu cau mua con nhap (Codex 549). `so` la mang
   chuoi theo thu tu dong; dong khong co trong mang giu so cu. Go 0 la bo
   dong. Tra { doc } de luu, hoac { loi } neu so hong hay bo het dong. */
function mrApSo(d, so) {
  var giu = [], loi = '';
  (d.items || []).forEach(function (it, i) {
    if (loi) return;
    var n = so[i] === undefined ? (it.qty || 0) : soGoTay(so[i]);
    if (isNaN(n) || n < 0) {
      loi = 'Dòng ' + (i + 1) + ' (' + (it.item_name || it.item_code) + '): số lượng phải là số từ 0 trở lên';
      return;
    }
    if (n === 0) return;
    var x = Object.assign({}, it);
    x.qty = n;
    x.stock_qty = n * (it.conversion_factor || 1);
    x.idx = giu.length + 1;
    giu.push(x);
  });
  if (loi) return { loi: loi };
  if (!giu.length) return { loi: 'Mọi dòng đều bằng 0. Đợt này không cần mua thì cứ để phiếu nháp, máy tự xoá sau 2 ngày.' };
  var doc = Object.assign({}, d);
  doc.items = giu;
  return { doc: doc };
}

/* v1073: khối phiếu xuất dùng trong phiếu bánh chụp hình. Bình thường máy soạn khi bếp hoàn tất lệnh;
   nút soạn tay chỉ hiện khi kho đã có bánh mà máy chưa soạn. */
async function mrChupVe(ten) {
  var o = document.getElementById('mrChup'), kq;
  o.innerHTML = '<div class="sec">Phiếu xuất dùng</div><div class="card" style="padding:14px;font-size:14px;color:#6b7280">Đang xem...</div>';
  try { kq = await api('vagabond.banh_chup_hinh.tinh_trang', { phieu: ten }); }
  catch (e) { kq = { loi: errMsg(e) || 'Chưa đọc được phiếu xuất dùng. Lùi lại rồi mở lại phiếu.' }; }
  if (document.getElementById('mrChup') !== o) return;
  var MAU = { 'Đã ghi sổ': 'g', 'Chờ ghi sổ': 'w' };
  var ds = (kq.phieu || []).map(function (p) {
    return '<div class="li" role="button" tabindex="0" data-phim="1" data-xk="' + h(p.name) + '" style="min-height:44px"><div class="lt"><div class="l1">' + h(p.name) + '</div></div><span class="st ' + (MAU[p.tt] || 'n') + '">' + h(p.tt) + '</span></div>';
  }).join('');
  var chu = kq.loi || (kq.con ? (kq.soan_duoc ? 'Bánh đã có trong kho của bếp mà chưa có phiếu xuất dùng.' : 'Phiếu được soạn sẵn khi bếp làm xong và bánh vào kho.') : '');
  o.innerHTML = '<div class="sec">Phiếu xuất dùng</div><div class="card">' + (ds ? '<div class="lst">' + ds + '</div>' : '') +
    (chu ? '<div style="padding:14px;font-size:14px;color:#475467;line-height:1.5">' + h(chu) + '</div>' : '') +
    (kq.soan_duoc ? '<div style="padding:0 14px 14px"><button class="btn gh" id="mrChupSoan" style="min-height:44px">Soạn phiếu xuất dùng</button></div>' : '') + '</div>';
  o.onclick = function (e) {
    var r = e.target.closest('[data-xk]');
    if (r) { var n = r.getAttribute('data-xk'); go(function () { return scrXkNbView(n); }); }
  };
  var nut = document.getElementById('mrChupSoan');
  if (nut) nut.onclick = async function () {
    busy(1);
    try { var r = await api('vagabond.banh_chup_hinh.soan', { phieu: ten }); toast('Đã soạn phiếu xuất dùng ' + r.name + ', chờ quản lý kho ghi sổ'); }
    catch (e) { toast(errMsg(e), 5000); } finally { busy(0); }
    if (document.getElementById('mrChup') === o) mrChupVe(ten);
  };
}

/* ---------- Yêu cầu điều chuyển: còn thiếu gì, ai làm tiếp (v1172, anh Việt 28/12/2026) ----------
   Trước đây phiếu có nút "Đã nhận hàng" lập thêm một phiếu chuyển nữa, nên hai tháng không ai dám bấm, và
   giao một phần thì không ai thấy món nào còn thiếu. Nay kho xuất ghi sổ một lần lúc chuyển; phiếu này cho
   thấy từng món xin, đã giao, còn thiếu theo đơn vị kho. Máy chủ: vagabond/phieu_xin.py. Tiền tố mrDc. */

/* THUẦN: phiếu còn món nào chờ giao. */
function mrDcCon(dc) { return !!(dc && (dc.dong || []).some(function (x) { return x.con > 0; })); }

/* THUẦN: khối dưới từng món. */
function mrDcDong(x) {
  if (!x) return '';
  var o = function (t, v) { return '<div><div class="s1" style="font-size:13px;color:#667085">' + t + '</div><div class="s2">' + num(v) + ' ' + h(x.dvt) + '</div></div>'; };
  var tt = x.con > 0 ? (x.da_giao > 0 ? ['w', 'Còn thiếu'] : ['b', 'Chờ giao']) : (x.da_giao > 0 ? ['g', 'Đã giao'] : ['', 'Thôi không giao']);
  var dong = [];
  if (x.con > 0 && x.nghi) dong.push('<b style="color:#b45309">Số xin lớn bất thường: ' + num(x.sl_xin) + ' ' + h(x.dvt_xin) + ' là ' + num(x.xin) + ' ' + h(x.dvt) + '. Nhầm đơn vị thì bấm Thu lại rồi xin đúng số.</b>');
  if (x.con > 0) dong.push((x.ton > 0 ? 'Kho xuất còn ' + num(x.ton) + ' ' + h(x.dvt) : 'Kho xuất đã hết') + (x.khac || []).map(function (k) { return ', ' + h(shortWh(k.kho)) + ' có ' + num(k.ton); }).join('') + '.');
  if (x.ly_do) dong.push(h(x.ly_do).replace(/\n/g, '<br>'));
  return '<div class="stk">' + (x.dvt !== x.dvt_xin ? o('Xin', x.xin) : '') + o('Đã giao', x.da_giao) + o('Còn thiếu', x.con) + '</div>' +
    '<div style="padding:10px 14px;font-size:13.5px;line-height:1.5;color:#475467;overflow-wrap:anywhere"><span class="st ' + tt[0] + '" style="font-size:13px' + (tt[0] ? '' : ';background:#eef0f3;color:#475467') + '">' + tt[1] + '</span>' +
    dong.map(function (c) { return '<div style="margin-top:6px">' + c + '</div>'; }).join('') + '</div>';
}

/* THUẦN: các phiếu chuyển đã lập và những việc làm được với phần còn thiếu. */
function mrDcKhoi(dc, loi) {
  if (loi) return '<div class="card" style="padding:14px;font-size:14px;color:#b42318;line-height:1.5">' + h(loi) + ' Lùi lại rồi mở lại phiếu.</div>';
  if (!dc) return '';
  var MAU = { 'Đã nhận đủ': 'g', 'Nhận thiếu': 'r' };
  var s = '';
  if ((dc.chuyen || []).length) {
    s += '<div class="sec">Phiếu chuyển của kho xuất</div><div class="lst">' + dc.chuyen.map(function (c) {
      var chu = c.nhap ? 'Đang soạn' : (c.nhan || 'Đã chuyển');
      return '<div class="li" role="button" tabindex="0" data-phim="1" data-dcx="' + h(c.name) + '"' + (c.nhap ? ' data-dcnhap="1"' : '') + ' style="min-height:44px"><div class="lt"><div class="l1">' + h(c.name) + '</div><div class="l2">' + dmy(c.ngay) +
        (c.tra ? ' &middot; phần thiếu đã trả lại kho xuất' : '') + '</div></div><span class="st ' + (MAU[c.nhan] || (c.nhap ? 'w' : 'b')) + '">' + h(chu) + '</span></div>';
    }).join('') + '</div><div style="padding:6px 4px 0;font-size:13px;color:#475467;line-height:1.5">Hàng đã tới thì bấm vào phiếu chuyển để đếm và xác nhận.</div>';
  }
  if ((dc.tiep || []).length) s += '<div class="sec">Đã chuyển sang xin kho khác</div><div class="lst">' + dc.tiep.map(function (n) {
    return '<div class="li" role="button" tabindex="0" data-phim="1" data-dctiep="' + h(n) + '" style="min-height:44px"><div class="lt"><div class="l1">' + h(n) + '</div></div></div>';
  }).join('') + '</div>';
  var nut = [];
  if (dc.xin_kho_khac && mrDcKho(dc).length) nut.push('<button class="btn gh" id="dcKhac" style="min-height:44px">Xin từ kho đang có hàng</button>');
  if (dc.khong_giao) nut.push('<button class="btn gh" id="dcKhong" style="min-height:44px">Không giao phần còn thiếu</button>');
  if (dc.thu_lai) nut.push('<button class="btn gh" id="dcThu" style="min-height:44px">Thu lại phần chưa giao</button>');
  return s + (nut.length ? '<div class="sec">Phần còn thiếu</div><div style="display:flex;flex-direction:column;gap:9px">' + nut.join('') + '</div>' : '');
}

/* THUẦN: mỗi kho khác giao được những món nào của phần còn thiếu, kho giao được nhiều món đứng trước.
   Kho đó không đủ thì chỉ xin phần có, phần còn lại vẫn chờ ở phiếu này. */
function mrDcKho(dc) {
  var kho = {};
  (dc.dong || []).forEach(function (x) {
    if (x.con > 0) (x.khac || []).forEach(function (k) {
      (kho[k.kho] = kho[k.kho] || []).push({ ten: x.ten, sl: Math.min(x.con, k.ton), chu: x.ten_mon + ' ' + num(Math.min(x.con, k.ton)) + ' ' + x.dvt });
    });
  });
  return Object.keys(kho).map(function (k) { return { kho: k, dong: kho[k] }; }).sort(function (a, b) { return b.dong.length - a.dong.length; });
}

function mrDcNoi(b, d, dc, laiMan) {
  function bam(id, ham) { var n = document.getElementById(id); if (n) n.onclick = ham; }
  async function goi(cua, them, xong) {
    busy(1);
    try { var r = await api('vagabond.phieu_xin.' + cua, Object.assign({ name: d.name }, them)); toast(xong(r), 5000); }
    catch (e) { toast(errMsg(e), 6000); } finally { busy(0); }
    laiMan();
  }
  var conDong = JSON.stringify((dc.dong || []).filter(function (x) { return x.con > 0; }).map(function (x) { return { ten: x.ten, sl: x.con }; }));
  b.addEventListener('click', function (e) {
    var c = e.target.closest('[data-dcx]'), t = e.target.closest('[data-dctiep]');
    if (c) { var n = c.getAttribute('data-dcx'), nhap = c.hasAttribute('data-dcnhap'); return go(function () { return nhap ? scrXkView(n) : scrNhanDcXacNhan(n); }); }
    if (t) { var p = t.getAttribute('data-dctiep'); go(function () { return scrMRView(p, typeOf('Material Transfer')); }); }
  });
  bam('dcThu', async function () {
    if (!await confirmSheet('Thu lại phần chưa giao?', 'Kho xuất thôi soạn phần còn thiếu của phiếu này. Hàng đã giao giữ nguyên.', 'Thu lại')) return;
    goi('thu_lai', { dong: conDong }, function () { return 'Đã thu lại phần chưa giao của ' + d.name; });
  });
  bam('dcKhong', async function () {
    var ly = await promptSheet('Vì sao không giao?', 'Ví dụ: hết hàng, tuần sau mới về');
    if (!ly) return;
    goi('khong_giao', { ly_do: ly, dong: conDong }, function () { return 'Đã báo người xin: không giao phần còn thiếu'; });
  });
  bam('dcKhac', async function () {
    var ds = mrDcKho(dc);
    var k = await hoiChon('Xin phần còn thiếu từ kho nào?', 'Máy lập phiếu xin mới gửi kho đó, phần này thôi chờ ở phiếu hiện tại.', ds.map(function (x) {
      return { k: x.kho, nhan: shortWh(x.kho), mo_ta: x.dong.slice(0, 3).map(function (y) { return y.chu; }).join(', ') + (x.dong.length > 3 ? ' và ' + (x.dong.length - 3) + ' món nữa' : '') };
    }));
    var chon = ds.filter(function (x) { return x.kho === k; })[0];
    if (!chon) return;
    goi('xin_kho_khac', { kho: k, dong: JSON.stringify(chon.dong.map(function (y) { return { ten: y.ten, sl: y.sl }; })) }, function (r) { return 'Đã gửi phiếu xin ' + r.name + ' cho ' + shortWh(k); });
  });
}

/* Lần nhận dở từ nút "Đã nhận hàng" cũ (bỏ ở v1172): đã thành phiếu thì báo, chưa thì xoá vì máy chủ không
   nhận lần đó nữa. Không hỏi được máy chủ thì giữ lại, mở lần sau xử tiếp. */
async function mrDongLanCho(ten) {
  var cho;
  try { cho = docLanCho(ten); } catch (e) { return; }
  if (!cho) return;
  try {
    var kq = await api('vagabond.lan_nhan.tra_lan_nhan', { ma_lan_nhan: cho.ma_lan });
    ghiLanCho(ten, null);
    if (kq && kq.co && kq.docstatus === 1) toast('Lần nhận trước đã ghi thành phiếu ' + kq.name + '.', 5000);
  } catch (e2) { }
}

async function scrMRView(name, T) {
  frame(name, '<div class="emp"><div class="e1">⏳</div></div>');
  var d = await api('frappe.client.get', { doctype: 'Material Request', name: name });
  var dlv = {}, dc = null, dcLoi = '';
  if (d.material_request_type === 'Material Transfer' && d.docstatus === 1) {
    await mrDongLanCho(name);
    try { dc = await api('vagabond.phieu_xin.tinh_trang', { name: name }); }
    catch (eDc) { dcLoi = errMsg(eDc) || 'Chưa đọc được phần đã giao.'; }
  }
  var dcDong = {};
  ((dc && dc.dong) || []).forEach(function (x) { dcDong[x.ten] = x; });
  if (T.key === 'Manufacture' && d.docstatus === 1) {
    try {
      var sedRows = await getList('Stock Entry Detail', {
        parent: 'Stock Entry',
        fields: ['material_request_item', 'transfer_qty'],
        filters: { material_request: name, docstatus: 1 },
        limit_page_length: 0
      });
      (sedRows || []).forEach(function (x) {
        if (!x.material_request_item) return;
        dlv[x.material_request_item] = (dlv[x.material_request_item] || 0) + (x.transfer_qty || 0);
      });
    } catch (eDlv) { }
  }
  var CU_MAU = { 'Chờ mua': '#8a8f98', 'Đang xử lý': '#c77700', 'Đã đặt NCC': '#1a73c7', 'Về một phần': '#7a4bbf', 'Đã nhập kho': '#1f9254', 'Lấy từ kho nội bộ': '#0a8f9e', 'Đã dừng': '#c0392b' };
  function chipCU(v) {
    if (!v) return '';
    return '<span style="display:inline-block;margin-top:5px;padding:2px 9px;border-radius:11px;font-size:12px;font-weight:600;color:#fff;background:' + (CU_MAU[v] || '#8a8f98') + '">' + h(v) + '</span>';
  }
  var laMua = d.material_request_type === 'Purchase';
  /* Phieu mua con nhap: nguoi giu kho sua so tung dong roi Luu nhap hay Gui
     duyet (Codex 549). Phieu may soan chi la goi y theo luong dung. */
  var suaSo = laMua && d.docstatus === 0;
  var rows = (d.items || []).map(function (it, i) {
    return '<div class="ic1"><div class="ih"><div class="n">' + (i + 1) + '</div>' +
      '<div class="in">' + h(it.item_name || it.item_code) + '<div class="ig">Mã: ' + h(it.item_code) + '</div>' + (laMua ? chipCU(it.trang_thai_cung_ung) : '') + '</div></div>' +
      '<div class="stk">' + (suaSo ? '' : '<div><div class="s1">Số lượng</div><div class="s2">' + num(it.qty) + ' ' + h(it.uom) + '</div></div>') +
      (T.hasTime ? '<div><div class="s1">' + h(T.timeLabel) + '</div><div class="s2">' + h(it.gio_can_lay ? String(it.gio_can_lay).slice(0, 5) : '-') + '</div></div>' : '') +
      '<div><div class="s1">Ngày cần</div><div class="s2">' + dmy(it.schedule_date) + '</div></div>' + (laMua && it.ncc_dat_hang ? '<div><div class="s1">Nhà cung cấp</div><div class="s2">' + h(it.ncc_dat_hang) + '</div></div>' : '') + (laMua && it.ngay_hen_giao ? '<div><div class="s1">NCC hẹn giao</div><div class="s2">' + dmy(it.ngay_hen_giao) + '</div></div>' : '') + ((dlv[it.name] || 0) > 0.0001 ? '<div><div class="s1">Đã giao</div><div class="s2">' + num(dlv[it.name] / (it.conversion_factor || 1)) + ' ' + h(it.uom) + '</div></div>' : '') + '</div>' + mrDcDong(dcDong[it.name]) +
      (suaSo ? '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng cần mua (gõ 0 để bỏ dòng)</div>' +
        '<div class="qr"><div class="stp"><input type="text" data-oso="1" inputmode="decimal" min="0" step="any" data-q="' + i + '" value="' + (it.qty || 0) + '"></div>' +
        '<div class="uom" style="display:flex;align-items:center;justify-content:center">' + h(it.uom) + '</div></div></div></div>' : '') +
      (it.description && it.description.replace(/<[^>]*>/g, '').trim() && it.description.indexOf(it.item_name) < 0 ?
        '<div style="padding:10px 14px;font-size:13.5px;color:#5a6070">' + h(it.description.replace(/<[^>]*>/g, '').trim()) + '</div>' : '') +
      '</div>';
  }).join('');
  var b = frame(name, '<div class="card">' +
    '<div class="kv"><span>Loại phiếu</span><b>' + h(T.title) + '</b></div>' +
    (mrChup(d) ? '<div class="kv"><span>Làm bánh để</span><b>Chụp hình, không bán</b></div>' : '') +
    '<div class="kv"><span>Ngày lập</span><b>' + dmy(d.transaction_date) + '</b></div>' +
    '<div class="kv"><span>Ngày cần</span><b>' + dmy(d.schedule_date) + '</b></div>' +
    (d.set_from_warehouse ? '<div class="kv"><span>Kho xuất</span><b>' + h(shortWh(d.set_from_warehouse)) + '</b></div>' : '') +
    (d.set_warehouse ? '<div class="kv"><span>Kho nhận</span><b>' + h(shortWh(d.set_warehouse)) + '</b></div>' : '') +
    (d.bo_phan_yeu_cau ? '<div class="kv"><span>Bộ phận yêu cầu</span><b>' + h(d.bo_phan_yeu_cau) + '</b></div>' : '') +
    (d.nguoi_yeu_cau ? '<div class="kv"><span>Người yêu cầu</span><b>' + h(d.nguoi_yeu_cau) + '</b></div>' : '') +
    (d.custom_bep_nhan ? '<div class="kv"><span>Bếp nhận</span><b>' + h(d.custom_bep_nhan) + '</b></div>' : '') +
    (T.key === 'Manufacture' ? '<div class="kv"><span>Trạng thái bếp</span><b>' + h(d.trang_thai_bep || 'Chưa làm') + (d.bep_nguoi_xong ? ' (' + h(d.bep_nguoi_xong) + ')' : '') + '</b></div>' : '') +
    '<div class="kv"><span>Trạng thái</span><b>' + h(vnSt(d.status)) + '</b></div>' +
    '<div class="kv"><span>Người lập</span><b>' + h(d.nguoi_lap_ten || d.owner) + '</b></div>' + (laMua && d.trang_thai_cung_ung ? '<div class="kv"><span>Cung ứng</span><b>' + chipCU(d.trang_thai_cung_ung) + (d.tom_tat_cung_ung ? '<div style="font-weight:400;font-size:12.5px;color:#5a6070;margin-top:3px">' + h(d.tom_tat_cung_ung) + '</div>' : '') + '</b></div>' : '') + '</div>' +
    (suaSo ? '<div style="padding:2px 16px 0;font-size:12.5px;color:#8a8f9c;line-height:1.5">' +
      (d.vgb_may_soan ? 'Hệ thống soạn, số chỉ là gợi ý. ' : '') +
      'Sửa số từng dòng, gõ 0 để bỏ dòng. Lưu nháp để làm tiếp sau; Gửi duyệt thì thu mua mới gom được, gửi rồi không sửa nữa.</div>' : '') +
    (mrChup(d) && d.docstatus === 1 ? '<div id="mrChup"></div>' : '') +
    '<div class="sec">' + (d.items || []).length + ' hàng hoá</div>' + rows + mrDcKhoi(dc, dcLoi),
    (suaSo ? { footer: '<div style="display:flex;gap:10px"><button class="btn" id="vLuu" style="background:#fff;color:#101828;border:1px solid #d0d5dd">Lưu nháp</button><button class="btn" id="vSub">Gửi duyệt</button></div>' }
      : d.docstatus === 0 ? { footer: '<button class="btn" id="vSub">Gửi duyệt</button>' }
      : (mrDcCon(dc) ? { footer: '<button class="btn" id="vSoan">🧺 Soạn hàng (kho xuất)</button>' }
      : (canGiaoBep(d, dlv) ? { footer: '<button class="btn" id="vGiao">🚚 Giao hàng sang ' + h(shortWh(d.set_warehouse)) + '</button>' } : {}))));
  if (document.getElementById('mrChup')) mrChupVe(d.name);
  if (dc) mrDcNoi(b, d, dc, function () { return scrMRView(name, T); });
  var sn = document.getElementById('vSoan');
  if (sn) sn.onclick = function () {
    ckPhieuMoi(d.set_from_warehouse || '', d.set_warehouse || '', d.name);
    go(scrXkCkNew);
  };
  var gb = document.getElementById('vGiao');
  if (gb) gb.onclick = function () {
    var srcW = bepWhFg(d.custom_bep_nhan);
    if (!srcW) return toast('Phiếu chưa ghi bếp nhận nên chưa biết xuất từ kho nào');
    go(function () {
      scrRecvTransfer(d, {
        src: srcW,
        doneMap: dlv,
        title: 'Giao hàng ',
        okLabel: 'Xác nhận giao hàng',
        emptyMsg: 'Phiếu này đã giao đủ hàng',
        remarks: 'Bếp giao hàng cho kho nhận theo phiếu '
      });
    });
  };
  function soDaGo() {
    var so = [];
    Array.prototype.forEach.call(b.querySelectorAll('[data-q]'), function (o) { so[+o.getAttribute('data-q')] = o.value; });
    return so;
  }
  var lv = document.getElementById('vLuu');
  if (lv) lv.onclick = async function () {
    var r = mrApSo(d, soDaGo());
    if (r.loi) return toast(r.loi);
    busy(1);
    try { await api('frappe.client.save', { doc: r.doc }); toast('Đã lưu nháp ' + name); }
    catch (err) { toast(errMsg(err)); return; } finally { busy(0); }
    scrMRView(name, T);
  };
  var s = document.getElementById('vSub');
  if (s) s.onclick = async function () {
    var r = suaSo ? mrApSo(d, soDaGo()) : { doc: d };
    if (r.loi) return toast(r.loi);
    if (!await confirmSheet('Gửi duyệt phiếu?', 'Sau khi gửi sẽ không sửa được nội dung.', 'Gửi duyệt')) return;
    busy(1);
    try {
      /* Luu so da sua TRUOC roi moi gui: gui hong thi so vua go van con. */
      var luu = suaSo ? await api('frappe.client.save', { doc: r.doc }) : r.doc;
      await api('frappe.client.submit', { doc: luu || r.doc });
      toast('Đã gửi phiếu ' + name); back();
    }
    catch (err) { toast(errMsg(err)); } finally { busy(0); }
  };
}

/* ---------- 6b. Bếp giao hàng theo phiếu yêu cầu sản xuất ---------- */
/* Man "Nhan hang" KHONG con tu chon lo nua (06/09/2026, #206).
   Truoc day o day co ham fefoPick tu goi get_batch_qty roi tu xep FEFO.
   Ba cai sai cua no:
     - goi get_batch_qty khong kem co for_stock_levels, ma khong co co do
       thi ERPNext loc bo moi lo qua han. Do that ngay 06/09: NVLT00109 con
       330.000 gram o Kho Lab, ham nay chi thay 50.000, con 280.000 nam o
       ba lo qua han. Bep xin nhan qua 50.000 la man hinh bao "khong du lo
       hang" trong khi kho van con hang.
     - khong co vong vet lo qua han, khong co ma thay the, va cau bao thieu
       khong noi duoc kho nao con bao nhieu.
     - viet lai mot lan thu hai cai luat da nam o may chu (dieu 18).
   Nay man hinh gui dong phieu KHONG kem batch_no, va lo_hang.gan_lo o
   before_validate cua Stock Entry chon lo. Mot nguon duy nhat. */

var rcv = { mr: null, rows: [], ma_lan: '', cho: null };

/* MA LAN NHAN: sinh o man hinh, moi lan mo man mot ma. May chu ghi ma vao o
   duy nhat cua Stock Entry, nen hai lan gui cung ma chi ra MOT phieu. Doc
   dau vagabond/lan_nhan.py. Codex P1 tren PR #222 vong 3. */
function sinhMaLanNhan() {
  return 'LN-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
}

/* LAN NHAN DANG CHO XAC NHAN (Codex P1 vong 4 tren PR #222).

   Vong 3 sinh ma moi moi khi sua so luong, ke ca sau khi lan gui truoc mat
   phan hoi. Go lai dung 30 roi bam la mot ma khac, hai ma di lot qua o duy
   nhat, kho tru hai lan. Nen tu vong 4:

   - NGAY TRUOC khi gui, ghi ca ma lan ma payload xuong localStorage theo
     phieu va nguoi dung. Phan hoi ve (thanh cong, hay may chu tu choi ro
     rang ở lần gửi đầu) thi xoa. Retry lỗi luôn GIỮ mã cũ:
     luc do khong biet may chu da ghi hay chua.
   - Con lan dang cho thi man KHOA o so luong. Nut duy nhat la "Tra lai va
     gui lai lan truoc": gui lai DUNG ma va DUNG payload da luu. May chu tra
     ve phieu cu neu lan truoc da toi noi, tao moi neu chua. Sua so trong o
     KHONG phai bang chung cua mot lan nhan vat ly moi.
   - Mo lai man, tai lai trang, thoat ra vao lai: doc lai tu localStorage,
     va tu hoi may chu (tra_lan_nhan) xem lan do da co phieu chua. Co roi
     thi bao va xoa, chua thi giu khoa.
   - Lan truoc xac nhan xong thi quay ve man chi tiet: so con phai nhan duoc
     tai lai tu phieu, va lan nhan tiep theo moi duoc cap ma moi. */
function khoaLanCho(mr) { return 'vgbLanNhanCho:' + ((S && S.user) || '') + ':' + mr; }
function docLanCho(mr) {
  var t = localStorage.getItem(khoaLanCho(mr));
  if (t === null) return null;
  var lan = JSON.parse(t);
  if (!lan || !lan.ma_lan || lan.phieu !== mr || !Array.isArray(lan.dong) || !lan.dong.length)
    throw new Error('Dữ liệu lần nhận chờ bị lỗi. Liên hệ quản lý để đối chiếu phiếu trước khi nhận tiếp.');
  return lan;
}
function ghiLanCho(mr, lan) {
  if (lan) {
    var t = JSON.stringify(lan);
    localStorage.setItem(khoaLanCho(mr), t);
    if (localStorage.getItem(khoaLanCho(mr)) !== t)
      throw new Error('Chưa lưu được lần nhận. Kiểm tra bộ nhớ trình duyệt rồi thử lại.');
  } else {
    localStorage.removeItem(khoaLanCho(mr));
    if (localStorage.getItem(khoaLanCho(mr)) !== null)
      throw new Error('Chưa xoá được lần chờ. Kiểm tra bộ nhớ trình duyệt rồi tra lại phiếu.');
  }
}
/* Frappe app.py rollback request bị từ chối; response.py trả tên lớp con,
   nên không so tên ValidationError. Chỉ áp dụng cho lần gửi đầu qua
   daGui && !cho; lỗi retry không chứng minh lần trước chưa ghi sổ.
   Phải có exc_type của Frappe; HTTP lỗi từ cổng mạng không xác nhận
   được kết quả request, kể cả 500/520/524. */
function loiDaChacHong(err) {
  var st = err && Number(err.status);
  return st >= 400 && st <= 500 && typeof err.exc_type === 'string' && !!err.exc_type;
}
function gioNgan(iso) {
  var d = iso ? new Date(iso) : null;
  if (!d || isNaN(d.getTime())) return '';
  return ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
}

async function scrRecvTransfer(mr, opt) {
  opt = opt || {};
  rcv.mr = mr;
  try {
    rcv.cho = docLanCho(mr.name);
  } catch (e) {
    rcv.loi_luu = true;
    frame('Nhận hàng ' + mr.name, '<div class="card">Không đọc được lần nhận đang chờ. Kiểm tra bộ nhớ trình duyệt và nhờ quản lý đối chiếu phiếu trước khi nhận tiếp.</div>', {});
    return;
  }
  rcv.loi_luu = false;
  rcv.ma_lan = rcv.cho ? rcv.cho.ma_lan : sinhMaLanNhan();
  rcv.rows = (mr.items || []).map(function (it) {
    var done = opt.doneMap ? ((opt.doneMap[it.name] || 0) / (it.conversion_factor || 1)) : (it.ordered_qty || 0);
    var left = (it.qty || 0) - done;
    return {
      row: it.name, item_code: it.item_code, item_name: it.item_name || it.item_code,
      uom: it.uom, stock_uom: it.stock_uom || it.uom, cf: it.conversion_factor || 1,
      max: left, qty: left > 0 ? left : 0, done: done
    };
  }).filter(function (r) { return r.max > 0.0001; });

  var src = opt.src || mr.set_from_warehouse || (mr.items && mr.items[0] && mr.items[0].from_warehouse) || '';
  var dst = mr.set_warehouse || (mr.items && mr.items[0] && mr.items[0].warehouse) || '';

  function bangCho() {
    var c = rcv.cho;
    if (!c) return '';
    var mon = (c.dong || []).map(function (x) { return h(x.item_code) + ' ' + num(x.qty) + ' ' + h(x.uom || ''); }).join(', ');
    return '<div class="card" style="border:1px solid #f0b429;background:#fff8e6">' +
      '<div style="font-weight:700;color:#8a5a00">⚠ Lần nhận lúc ' + gioNgan(c.luc) + ' chưa rõ kết quả</div>' +
      '<div style="font-size:13px;line-height:1.5;margin-top:4px">Mất phản hồi sau khi gửi: ' + mon +
      '. Chưa biết máy chủ đã ghi hay chưa nên ô số lượng đang khoá. Bấm nút bên dưới để máy tra lại đúng lần đó; ' +
      'đã ghi thì máy báo số phiếu và không ghi thêm, chưa ghi thì gửi lại đúng số cũ. Xong mới nhận tiếp được.</div></div>';
  }

  function draw() {
    var khoa = !!rcv.cho;
    var cards = rcv.rows.map(function (r, i) {
      return '<div class="ic1">' +
        '<div class="ih"><div class="n">' + (i + 1) + '</div>' +
        '<div class="in">' + h(r.item_name) + '<div class="ig">Mã: ' + h(r.item_code) + '</div></div></div>' +
        '<div class="stk"><div><div class="s1">Phiếu xin</div><div class="s2">' + num(r.max) + ' ' + h(r.uom) + '</div></div>' +
        (r.done > 0.0001 ? '<div><div class="s1">Đã nhận trước</div><div class="s2">' + num(r.done) + ' ' + h(r.uom) + '</div></div>' : '') +
        '</div>' +
        '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng thực nhận</div>' +
        '<div class="qr"><div class="stp"><button data-m="' + i + '"' + (khoa ? ' disabled' : '') + '>&minus;</button>' +
        '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + r.qty + '"' + (khoa ? ' disabled' : '') + '><button data-p="' + i + '"' + (khoa ? ' disabled' : '') + '>+</button></div>' +
        '<div class="uom" style="display:flex;align-items:center;justify-content:center">' + h(r.uom) + '</div></div></div></div>' +
        '</div>';
    }).join('');

    var head = bangCho() + '<div class="card">' +
      '<div class="kv"><span>Phiếu</span><b>' + h(mr.name) + '</b></div>' +
      '<div class="kv"><span>Kho xuất</span><b>' + h(shortWh(src) || '-') + '</b></div>' +
      '<div class="kv"><span>Kho nhận</span><b>' + h(shortWh(dst) || '-') + '</b></div>' +
      '</div>' +
      '<div style="padding:2px 16px 0;font-size:12.5px;color:#8a8f9c;line-height:1.5">Sửa lại số lượng nếu nhận thiếu. Bấm xác nhận là máy trừ kho ' + h(shortWh(src)) + ' và nhập vào kho ' + h(shortWh(dst)) + '. Lô hàng máy tự chọn theo hạn dùng gần nhất trước.</div>';

    var body = rcv.rows.length || khoa
      ? head + '<div class="sec">' + rcv.rows.length + ' hàng hoá</div>' + cards
      : head + '<div class="emp"><div class="e1">✅</div><div class="e2">' + h(opt.emptyMsg || 'Phiếu này đã nhận đủ hàng') + '</div></div>';

    var nhanNut = khoa ? 'Tra lại và gửi lại lần trước' : (opt.okLabel || 'Xác nhận nhập kho');
    var b = frame((opt.title || 'Nhận hàng ') + mr.name, body,
      (rcv.rows.length || khoa) ? { footer: '<button class="btn" id="rcOk">' + h(nhanNut) + '</button>' } : {});

    b.onclick = function (e) {
      var p = e.target.closest('[data-p]'), m = e.target.closest('[data-m]');
      var i = p ? +p.dataset.p : (m ? +m.dataset.m : -1);
      if (i < 0) return;
      if (rcv.cho) { toast('Đang chờ xác nhận lần nhận trước, chưa sửa số được'); return; }
      var r = rcv.rows[i];
      var v = (r.qty || 0) + (p ? 1 : -1);
      if (v < 0) v = 0;
      if (v > r.max) v = r.max;
      r.qty = Math.round(v * 1000000) / 1000000;
      /* Chua gui lan nao thi sua so la mot lan nhan khac: ma moi. */
      rcv.ma_lan = sinhMaLanNhan();
      var inp = b.querySelector('[data-q="' + i + '"]');
      if (inp) inp.value = r.qty;
    };
    b.addEventListener('input', function (e) {
      var q = e.target.closest('[data-q]'); if (!q) return;
      var i = +q.dataset.q, r = rcv.rows[i];
      if (rcv.cho) { q.value = r.qty; toast('Đang chờ xác nhận lần nhận trước, chưa sửa số được'); return; }
      var v = parseFloat(q.value); if (!(v >= 0)) v = 0;
      if (v > r.max) { v = r.max; q.value = v; toast('Không nhận quá số trên phiếu'); }
      r.qty = v;
      rcv.ma_lan = sinhMaLanNhan();
    });

    var ok = document.getElementById('rcOk');
    if (ok) ok.onclick = function () { doReceive(mr, src, dst, opt); };
  }
  draw();
  /* Co lan dang cho thi hoi may chu ngay: lan do da thanh phieu chua. */
  if (rcv.cho) traLanCho(mr);
}

/* Hoi may chu ve lan nhan dang cho. Da co phieu thi bao, xoa lan cho, ve
   man chi tiet de tai lai so con phai nhan. Chua co thi giu nguyen khoa. */
async function traLanCho(mr) {
  var c = rcv.cho;
  if (!c || RCV_DANG_GUI) return;
  var kq = null;
  try { kq = await api('vagabond.lan_nhan.tra_lan_nhan', { ma_lan_nhan: c.ma_lan }); } catch (e) { return; }
  if (kq && kq.co && rcv.cho && rcv.cho.ma_lan === c.ma_lan) {
    if (kq.docstatus !== 1) {
      if (kq.docstatus !== 2) {
        toast('Phiếu ' + kq.name + ' còn nháp. Bấm tra lại và gửi lại để hoàn tất đúng phiếu này.', 6000);
        return;
      }
      var daDoiChieu = await confirmSheet('Phiếu ' + kq.name + ' đã huỷ',
        'Phiếu này không xác nhận nhận hàng thành công. Chỉ đóng lần chờ sau khi đã đối chiếu với quản lý; sau đó mở lại phiếu để nhận một lần mới.',
        'Đã đối chiếu, đóng lần chờ');
      if (!daDoiChieu || RCV_DANG_GUI || !rcv.cho || rcv.cho.ma_lan !== c.ma_lan) return;
      try { ghiLanCho(mr.name, null); } catch (e) { toast(errMsg(e), 6000); return; }
      rcv.cho = null;
      rcv.ma_lan = sinhMaLanNhan();
      toast('Đã đóng lần chờ của phiếu đã huỷ ' + kq.name + '. Mở lại phiếu để kiểm số còn phải nhận.', 6000);
      back();
      setTimeout(function () { render(); }, 60);
      return;
    }
    try { ghiLanCho(mr.name, null); } catch (e) { toast(errMsg(e), 6000); return; }
    rcv.cho = null;
    rcv.ma_lan = sinhMaLanNhan();
    toast('Lần nhận lúc ' + gioNgan(c.luc) + ' đã được ghi từ trước (' + kq.name + '), không ghi thêm.', 5000);
    back();
    setTimeout(function () { render(); }, 60);
  }
}

var RCV_DANG_GUI = 0;   /* 1 khi mot lan nhap kho dang tren duong gui */

async function doReceive(mr, src, dst, opt) {
  opt = opt || {};
  if (rcv.loi_luu) return toast('Chưa đọc được lần nhận chờ. Nhờ quản lý đối chiếu trước khi nhận tiếp.');
  var cho = rcv.cho;
  var use = cho ? cho.dong : rcv.rows.filter(function (r) { return r.qty > 0.0001; });
  if (!use.length) return toast('Chưa nhập số lượng nào');
  if (!src) return toast('Phiếu chưa có kho xuất, không nhập kho được');
  if (!dst) return toast('Phiếu chưa có kho nhận, không nhập kho được');
  var ok = cho
    ? await confirmSheet('Tra lại lần nhận lúc ' + gioNgan(cho.luc),
        'Máy gửi lại đúng lần nhận đó (' + use.length + ' món). Đã ghi rồi thì không ghi thêm, chưa ghi thì ghi đúng số cũ.',
        'Tra lại và gửi lại')
    : await confirmSheet('Nhập hàng vào kho ' + shortWh(dst),
        'Máy sẽ trừ ' + use.length + ' món ở kho ' + shortWh(src) + ' và nhập vào kho ' + shortWh(dst) + '. Bút toán kho không sửa lại được.',
        'Xác nhận nhập kho');
  if (!ok) return;
  /* Chan bam kep trong luc dang gui. Day chi la chot o MAN HINH cho cung
     mot lan gui; chong trung THAT nam o may chu: rcv.ma_lan di kem moi lan
     gui, may chu tu choi tao phieu thu hai cho cung ma (xem lan_nhan.py). */
  if (RCV_DANG_GUI) return;
  RCV_DANG_GUI = 1;
  busy(1);
  var lan = cho;
  var daGui = false;
  try {
    if (!lan) {
      /* Dong phieu gui di KHONG kem batch_no. May chu chon lo o
         lo_hang.gan_lo, hook before_validate cua Stock Entry: no co vong vet
         lo qua han, co thu tu FEFO, va cau bao thieu noi duoc kho khac con
         bao nhieu. Man hinh khong lam viec do nua. */
      var items = [];
      for (var i = 0; i < use.length; i++) {
        var r = use[i];
        items.push({
          item_code: r.item_code, qty: r.qty, uom: r.uom, conversion_factor: r.cf || 1,
          s_warehouse: src, t_warehouse: dst,
          material_request: mr.name, material_request_item: r.row
        });
      }
      if (!items.length) { busy(0); RCV_DANG_GUI = 0; return toast('Không có dòng nào để nhập kho'); }
      if (!rcv.ma_lan) rcv.ma_lan = sinhMaLanNhan();
      lan = {
        ma_lan: rcv.ma_lan, phieu: mr.name, kho_xuat: src, kho_nhan: dst, dong: items,
        ghi_chu: (opt.remarks || 'Nhận hàng điều chuyển nội bộ trên app - phiếu ') + mr.name + ' - ' + (S.me.full_name || S.user),
        luc: new Date().toISOString()
      };
      /* Ghi TRUOC khi gui: mat phan hoi giua chung thi van con dau vet. */
      ghiLanCho(mr.name, lan);
      rcv.cho = lan;
    }
    /* MOT cua o may chu lam ca insert lan submit, keo theo ma lan nhan.
       Cung ma gui lai thi may chu tra ve dung phieu da tao. */
    daGui = true;
    var kq = await api('vagabond.lan_nhan.nhan_theo_phieu', {
      ma_lan_nhan: lan.ma_lan, phieu: lan.phieu, kho_xuat: lan.kho_xuat, kho_nhan: lan.kho_nhan,
      dong: lan.dong, cong_ty: COMPANY, ghi_chu: lan.ghi_chu
    });
    ghiLanCho(mr.name, null);
    rcv.cho = null;
    rcv.ma_lan = sinhMaLanNhan();
    busy(0);
    RCV_DANG_GUI = 0;
    toast((kq && kq.da_co ? 'Lần nhận này đã được ghi từ trước, không ghi thêm. ' : 'Đã nhập kho ' + shortWh(dst) + ' theo phiếu ' + mr.name) +
      ' (' + ((kq && kq.name) || '') + ')', 4500);
    back();
    setTimeout(function () { render(); }, 60);
  } catch (err) {
    busy(0); RCV_DANG_GUI = 0;
    if (daGui && !cho && loiDaChacHong(err)) {
      /* May chu da tra loi va tu choi: chac chan khong co phieu, tha khoa. */
      try { ghiLanCho(mr.name, null); } catch (e) { toast(errMsg(e), 6000); await scrRecvTransfer(mr, opt); return; }
      rcv.cho = null;
      rcv.ma_lan = sinhMaLanNhan();
      toast(errMsg(err), 6000);
    } else {
      /* Chua ro: giu ma va payload, khoa o so, bay bang canh bao. */
      toast(errMsg(err) + ' Lần nhận này đang chờ xác nhận, máy sẽ tra lại.', 7000);
    }
    await scrRecvTransfer(mr, opt);
  }
}

function errMsg(e) {
  var m = (e && (e.message || e._server_messages || '')) + '';
  try { var a = JSON.parse(e._server_messages); m = (typeof cauChan === 'function' && cauChan(a)) || JSON.parse(a[0]).message; } catch (x) { }
  /* v649: <br> của câu máy chủ thành xuống dòng thật (trước đây bị xoá nên ra
     "Pastry - Nguyên liệu - TVĐếm xong..."), trần 180 lên 320 ký tự để câu
     chặn kiểm kê còn đủ số phiếu và việc cần làm. */
  return (m || 'Có lỗi xảy ra').replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]*>/g, '')
    .replace(/\n{3,}/g, '\n\n').trim().slice(0, 320);
}



/* ---------- Hàng chuyển về kho tôi (anh Việt 18/08/2026) ----------

Anh nói bộ phận Bếp "đang bị nghẽn ở khâu nhận hàng". Em đọc lại luồng thì
thấy không ai chặn các bạn ấy cả: phiếu điều chuyển ở hệ này ghi sổ MỘT BƯỚC
bên kho xuất, nên hàng vào kho bếp ngay lập tức mà bên bếp không có màn nào
thấy nó đã về, về lúc nào, ai chuyển, gồm những gì.

Màn này lấp đúng chỗ trống đó, và nó CHỈ ĐỌC. Bước "xác nhận đã nhận" và xử
lý nhận thiếu (chênh lệch sinh bút toán hao hụt) đụng vào giá vốn nên phải
chờ anh Việt duyệt phương án trước - em để trong bảng mapping luồng kho. */
var HVK = { ngay: 14, mo: '' };

/* v619 (anh Viet 28/10/2026): tin Zalo "Da chuyen hang giua kho" mo thang
   dung phieu tren man nay: /hang-chuyen-ve-kho-toi?mo=PDC-2026-00602.
   Chi doc tham so khi dung duong cua man nay, ma phieu chi gom chu, so,
   gach noi. Phieu tu tin co the cu hon 14 ngay nen mo rong ra 30 ngay. */
function hvkTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/hang-chuyen-ve-kho-toi') return null;
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return null; }
  mo = mo.trim();
  if (!mo || !/^[A-Za-z0-9-]{3,40}$/.test(mo)) return null;
  return { mo: mo, ngay: 30 };
}
try {
  var hvkDau = hvkTuDiaChi(location.search, location.pathname);
  if (hvkDau) { HVK.mo = hvkDau.mo; HVK.ngay = hvkDau.ngay; }
} catch (eHvk) { }

async function scrHangVeKho() {
  vgbCss();
  frame('Hàng chuyển về kho tôi', '<div class="emp"><div class="e1">⏳</div><div>Đang xem hàng về kho...</div></div>');
  var kq;
  try { kq = await api('vagabond.xuat_kho.hang_chuyen_ve', { so_ngay: HVK.ngay }); }
  catch (e) {
    return frame('Hàng chuyển về kho tôi',
      '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>');
  }
  if (!kq.co_kho) {
    return frame('Hàng chuyển về kho tôi',
      '<div class="emp"><div class="e1">🏷️</div><div>' + h(kq.nhac || 'Chưa khai kho phụ trách.') + '</div></div>');
  }
  var ds = kq.ds || [];
  var html =
    '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 8px;line-height:1.6">' +
    'Hàng các kho khác đã chuyển sang <b>' + h((kq.kho || []).join(', ')) + '</b>. ' +
    'Bấm một phiếu để xem danh sách hàng bên trong.</div>' +
    '<div style="padding-bottom:10px">' + locGon([{ ten: 'Khoảng ngày', ngay: 1, html: '<div class="chips">' +
    [[7, '7 ngày'], [14, '14 ngày'], [30, '30 ngày']].map(function (x) {
      return '<div class="chip' + (HVK.ngay === x[0] ? ' on' : '') + '" data-hvn="' + x[0] + '">' + x[1] + '</div>';
    }).join('') + '</div>' }]) + '</div>';

  if (!ds.length) {
    html += '<div class="emp"><div class="e1">📦</div><div>Không có phiếu nào chuyển về kho của bạn trong ' +
      HVK.ngay + ' ngày qua.</div></div>';
  } else {
    html += '<div class="card">' + ds.map(function (x) {
      var mo = HVK.mo === x.ma;
      return '<div style="border-bottom:1px solid #f2f4f7">' +
        '<div data-hvm="' + h(x.ma) + '" style="padding:12px 14px;display:flex;gap:10px;align-items:center;cursor:pointer">' +
        '<div style="flex:1;min-width:0">' +
        '<b style="font-size:13.5px">' + h(x.kho_xuat || 'Kho khác') + ' → ' + h(x.kho_nhan) + '</b>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' +
        dmy(x.ngay) + (x.gio ? ' ' + h(x.gio) : '') + ' · ' + h(x.nguoi_ten) + ' · ' + h(x.ma) + '</div></div>' +
        '<div style="text-align:right"><b style="font-size:14px;color:#0f766e">' + money(x.so_dong) + ' món</b>' +
        '<div style="font-size:11px;color:#9ca3af">' + money(x.tong_sl) + ' đơn vị</div></div>' +
        '<span style="color:#c3c8d4;font-size:20px">' + (mo ? '&#8964;' : '&#8250;') + '</span></div>' +
        (mo
          ? '<div style="padding:0 14px 12px">' + (x.hang || []).map(function (m) {
            return '<div style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #f6f7f9;font-size:12.5px">' +
              '<div style="flex:1;min-width:0">' + h(m.ten) + '<div style="font-size:11px;color:#aeb4bf">' + h(m.ma) + '</div></div>' +
              '<b style="color:#0f766e;white-space:nowrap">' + money(m.sl) + ' ' + h(m.dvt) + '</b></div>';
          }).join('') +
          (x.ghi_chu ? '<div style="font-size:11px;color:#98a2b3;margin-top:8px">' + h(x.ghi_chu) + '</div>' : '') +
          /* Nut xac nhan nhan hang (anh Viet chot phuong an A ngay
             02/09/2026). Man nay von CHI DOC; nut nay van khong dung toi so
             kho, no chi ghi lai loi khai cua nguoi nhan. Xem doan dai o dau
             vagabond/nhan_dieu_chuyen.py. */
          (x.da_nhan
            ? '<div style="font-size:11.5px;color:#0f766e;margin-top:10px;font-weight:600">' +
              '\u2713 ' + h(x.da_nhan) + (x.nhan_boi ? ' - ' + h(x.nhan_boi) : '') + '</div>'
            : (x.can_nhan === 0
              ? '<div style="font-size:13px;color:#475467;line-height:1.5;margin-top:10px">Kho này không phải bấm nhận: hàng đã vào kho khi kho giao ghi sổ. Chỉ khai khi đếm thấy lệch.</div>' : '') +
              '<button class="vxb o" data-hvx="' + h(x.ma) + '" style="margin-top:10px">' +
              (x.can_nhan === 0 ? 'Khai số đếm lệch' : '\u2713 X\u00e1c nh\u1eadn nh\u1eadn h\u00e0ng') + '</button>') +
          '</div>'
          : '') +
        '</div>';
    }).join('') + '</div>';
  }

  var b = frame('Hàng chuyển về kho tôi', html);
  /* Mo tu tin Zalo: cuon toi dung phieu dang mo. */
  if (HVK.mo) {
    try {
      var hvkDong = b.querySelector('[data-hvm="' + HVK.mo + '"]');
      if (hvkDong && hvkDong.scrollIntoView) hvkDong.scrollIntoView({ block: 'center' });
    } catch (eCuon) { }
  }
  b.querySelectorAll('[data-hvn]').forEach(function (n) {
    n.onclick = function () { HVK.ngay = +n.getAttribute('data-hvn'); HVK.mo = ''; go(scrHangVeKho, true); };
  });
  b.querySelectorAll('[data-hvm]').forEach(function (n) {
    n.onclick = function () {
      var m = n.getAttribute('data-hvm');
      HVK.mo = (HVK.mo === m) ? '' : m;
      go(scrHangVeKho, true);
    };
  });
  b.querySelectorAll('[data-hvx]').forEach(function (n) {
    n.onclick = function (ev) {
      /* Chan noi len: the cha co onclick dong lai phan dang mo, bam nut
         xac nhan ma the cha nghe duoc thi man tu sap lai truoc khi di. */
      ev.stopPropagation();
      var m = n.getAttribute('data-hvx');
      go(function () { return scrNhanDcXacNhan(m); });
    };
  });
}
