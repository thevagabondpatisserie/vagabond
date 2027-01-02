/* ---------- Van don: sales phan don, shipper giao kem anh, book xe, chi phi ---------- */
var vdNgay = null, vdLoc = null, vdTay = null;
/* canh: cạnh dài tối đa. Ảnh màn hình nhiều chữ nhỏ thì để lớn hơn mặc định, không thì mã cuốc nhoè. */
function vdChupAnh(cb, nguon, canh) {
  var inp = document.createElement('input');
  inp.type = 'file'; inp.accept = 'image/*';
  // Bo capture thi iOS va Android deu hien bang chon: chup anh moi HOAC
  // lay anh co san trong album. Truyen nguon la 'camera' neu cho nao do
  // muon ep mo thang camera.
  if (nguon === 'camera') inp.setAttribute('capture', 'environment');
  inp.onchange = function () {
    var f = inp.files && inp.files[0]; inp.remove(); if (!f) return;
    busy(true);
    var img = new Image();
    var url = URL.createObjectURL(f);
    img.onload = function () {
      var max = canh || 1280, w = img.width, h2 = img.height;
      if (w >= h2 && w > max) { h2 = Math.round(h2 * max / w); w = max; }
      else if (h2 > w && h2 > max) { w = Math.round(w * max / h2); h2 = max; }
      var cv = document.createElement('canvas'); cv.width = w; cv.height = h2;
      cv.getContext('2d').drawImage(img, 0, 0, w, h2);
      cv.toBlob(function (b) { URL.revokeObjectURL(url); cb(b); }, 'image/jpeg', 0.72);
    };
    img.onerror = function () { busy(false); baoTin('Không đọc được ảnh, vui lòng chụp lại.'); };
    img.src = url;
  };
  inp.style.display = 'none'; document.body.appendChild(inp); inp.click();
}
function vdUpload(blob, doctype, docname, fieldname) {
  return vdTaiAnh(blob, ({ anh_kiem_hop: 'kiem-hop-', anh_cuoc: 'cuoc-xe-' }[fieldname] || 'giao-') + docname, { doctype: doctype, docname: docname, fieldname: fieldname });
}
/* Tải một ảnh RIÊNG TƯ lên máy chủ, gan rỗng thì chưa gắn vào phiếu nào. */
async function vdTaiAnh(blob, ten, gan) {
  var fd = new FormData();
  fd.append('file', new File([blob], ten + '-' + Date.now() + '.jpg', { type: 'image/jpeg' }));
  fd.append('is_private', '1');
  Object.keys(gan).forEach(function (k) { fd.append(k, gan[k]); });
  var hd = {};
  hd['X-Frappe-' + 'CSRF-' + 'Token'] = frappe.csrf_token;
  var r = await fetch('/api/method/upload_file', { method: 'POST', headers: hd, body: fd });
  var j = await r.json();
  if (!r.ok || !j.message) throw new Error('Upload ảnh lỗi');
  return j.message.file_url;
}
/* Còn gỡ được ảnh giao hay chữ ký ra hay không.

   Đối soát COD rồi thì ảnh giao là căn cứ của một lần đối tiền thật. Chữ ký
   chặt hơn một nấc: đó là bằng chứng khách đã nhận hàng, nên chỉ gỡ được
   khi đơn còn chưa giao xong. Ký nhầm sau khi đã giao thì đường đúng là mời
   khách ký lại, bản mới đè lên bản cũ. Máy chủ chặn lại lần nữa. */
function vdGoDuocAnh(d) { return !d.da_doi_soat; }
function vdGoDuocKy(d) {
  return !d.da_doi_soat && (d.trang_thai === 'Chờ giao' || d.trang_thai === 'Đang giao');
}

async function vdGoAnh(d, truong) {
  var ten = truong === 'chu_ky' ? 'chữ ký của khách' : truong === 'anh_kiem_hop' ? 'ảnh kiểm hộp' : 'ảnh giao hàng';
  var ok = await xacNhan(
    'Gỡ ' + ten + ' khỏi vận đơn ' + d.name + '?\n\n' +
    'Tệp vẫn còn trên máy chủ, chỉ bỏ khỏi đơn này.' +
    (truong === 'chu_ky' ? '\n\nGỡ xong nhớ mời khách ký lại.' : ''),
    'Gỡ ' + ten, 'Gỡ');
  if (!ok) return;
  busy(true);
  try {
    await api('vagabond.van_don.go_anh', { name: d.name, truong: truong });
    busy(false);
    toast('Đã gỡ ' + ten, 3000);
    go(function () { return scrVdView(d.name); }, true);
  } catch (e) { busy(false); baoTin(errMsg(e) || 'Không gỡ được', 'Lỗi'); }
}

function vdLaShipper() { return hasRole('Shipper'); }
function vdLaKeToan() { return hasRole('Accounts User') || hasRole('Purchase User') || hasRole('System Manager'); }

/* v930 Theo dõi giao hàng (anh Việt 21/12/2026): khách nhận link
   delivery.thevagabondpatisserie.com/<mã> khi bánh rời tiệm. Đơn khách tự lấy,
   điều chuyển nội bộ không có link; đơn gọi hãng xe dùng cùng link (trang có nút Xem tài xế). */
var VD_HANG_XE = ['Ahamove', 'GreenSM', 'BE', 'Grab', 'Lalamove'];
function vdCoTheoDoi(d) {
  return !!d && !d.la_dieu_chuyen && !d.diem_pickup && d.kenh !== 'Khách tự lấy' && d.trang_thai !== 'Huỷ';
}
/* Nút "Đã lấy bánh, bắt đầu giao": chỉ đơn nhân viên giao hàng của tiệm chở, chưa bấm. */
function vdChoBatDau(d) {
  return vdCoTheoDoi(d) && VD_HANG_XE.indexOf(d.kenh) < 0 && !d.roi_bep_luc &&
    (d.trang_thai === 'Đang giao' || d.trang_thai === 'Chờ giao') &&
    (d.shipper ? d.shipper === frappe.session.user : vdLaShipper());
}
/* Vị trí người giao: màn Vận đơn của nhân viên giao hàng gửi mỗi phút khi đang chở đơn.
   Máy chủ trả luu 0 (không còn đơn đang chở) thì tắt, 5 phút sau thử lại khi mở màn.
   Bấm Đã lấy bánh thì bật lại ngay, không chờ 5 phút (Codex #917). */
var vdVT = { id: null, gui: 0, tat: 0 };
function vdBatViTri() {
  try {
    if (!vdLaShipper() || !navigator.geolocation || vdVT.id !== null) return;
    if (vdVT.tat && Date.now() - vdVT.tat < 300000) return;
    vdVT.id = navigator.geolocation.watchPosition(function (p) {
      if (Date.now() - vdVT.gui < 60000) return;
      vdVT.gui = Date.now();
      api('vagabond.theo_doi_giao.bao_vi_tri', { lat: p.coords.latitude, lng: p.coords.longitude }).then(function (kq) {
        if (kq && !kq.luu) vdTatViTri();
      }).catch(function () {});
    }, function () { vdTatViTri(); }, { enableHighAccuracy: true, maximumAge: 30000, timeout: 30000 });
  } catch (e) { vdVT.id = null; }
}
/* Vừa bấm Đã lấy bánh: bỏ thời gian nghỉ 5 phút, bật lại gửi vị trí ngay (Codex #917). */
function vdSauBatDau() { vdVT.tat = 0; vdBatViTri(); }
function vdTatViTri() {
  try { if (vdVT.id !== null) navigator.geolocation.clearWatch(vdVT.id); } catch (e) {}
  vdVT.id = null; vdVT.tat = Date.now();
}
async function vdChepLinkTheoDoi(name) {
  busy(true);
  var lk;
  try { lk = (await api('vagabond.theo_doi_giao.lay_link', { name: name })).link; busy(false); }
  catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa lấy được link', 'Lỗi'); return; }
  try { await navigator.clipboard.writeText(lk); toast('Đã chép link theo dõi, dán vào tin nhắn gửi khách.', 3000); }
  catch (e2) { baoTin(lk, 'Link theo dõi gửi khách'); }
}

/* Số chưa tới lượt không phải lỗi; tách ngày đang xem khỏi tồn quá hạn. */
function vdTomTatDongBo(kq) {
  var dong = ['Đã đồng bộ: ' + (kq.them || 0) + ' đơn mới, ' + (kq.lam_moi || 0) + ' đơn cập nhật.'];
  var doi = kq.doi_chieu || {};
  ['ngay', 'qua_han'].forEach(function (nhom) {
    var d = doi[nhom];
    if (!d || !d.can_kiem) return;
    dong.push((nhom === 'ngay' ? 'Ngày đang xem' : 'Đơn quá hạn') + ': đọc được ' + (d.doc_duoc || 0) + '/' + d.can_kiem + ' đơn trong lượt này.' +
      (d.chua_kiem ? ' Còn ' + d.chua_kiem + ' đơn chưa tới lượt.' : '') +
      (d.loi_doc ? ' ' + d.loi_doc + ' đơn lỗi đọc.' : ''));
  });
  if (doi.ngay && doi.ngay.chua_kiem) dong.push('Bấm Cập nhật đơn để kiểm tiếp ngày đang xem; chưa coi các đơn còn lại đã khớp.');
  if (doi.qua_han && doi.qua_han.chua_kiem) dong.push('Đơn quá hạn sẽ được kiểm tiếp ở các lượt tự động, không chặn ngày đang xem.');
  if (kq.loi && kq.loi.length) dong.push('Lỗi cần kiểm: ' + kq.loi.map(function (x) { return x.ma_don + ': ' + x.loi; }).join('\n'));
  return dong.join('\n');
}

// Bốn dữ liệu độc lập: tải cùng lúc để mở màn không chờ bốn lượt mạng.
// Lỗi danh sách vẫn chặn màn; danh mục phụ giữ fallback như trước.
async function vdNapDanhSach() {
  return Promise.all([
    api('vagabond.van_don.danh_sach', vdThamSo()),
    api('vagabond.van_don.bo_loc', { ngay: vdNgay }).catch(function () { return null; }),
    vtShipper ? Promise.resolve(vtShipper) : api('vagabond.van_don.ds_shipper').catch(function () { return []; }),
    vdNapDiem()
  ]);
}

/* v1097 (anh Việt 27/12/2026): Sales, quản lý, kế toán làm giao hàng ngay trên màn Đơn hàng. Màn này còn lại cho
   nhân viên giao hàng (chỉ thấy đơn của mình) và Thu mua; link cũ của người khác mở thẳng màn mới. */
async function scrVanDon() {
  if (coQuyenSdd()) { sdd.chon = null; return go(scrSoDonDatTruoc, true); }
  vdTuLamMoi();
  vdBatViTri();
  if (!vdNgay) vdNgay = today();
  frame('Vận đơn', '<div class="emp"><div class="e1">⏳</div><div>Đang tải vận đơn...</div></div>');
  var conMan = vgbManNay(scrVanDon);
  var ds, boLoc;
  if (vdVeSuong && vdDs && vdDsNgay === vdNgay) {
    vdVeSuong = 0;
    ds = vdDs;
  } else {
    vdVeSuong = 0;
    try {
      var nap = await vdNapDanhSach();
      ds = nap[0]; boLoc = nap[1]; vtShipper = nap[2];
    }
    catch (e) { if (conMan()) frame('Vận đơn', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
    /* Đã sang màn khác hoặc đã đổi ngày: danh sách và bộ lọc (số đơn thiếu thẻ
       khung giờ) là của lần mở cũ, không ghi đè ngày đang xem. Danh sách shipper
       là danh mục chung nên vẫn giữ. */
    if (!conMan()) return;
    vdDs = ds; vdDsNgay = vdNgay; vdBoLoc = boLoc;
  }
  if (!conMan()) return;
  var chonMode = !!window.vdChon;
  /* Hai nut lui/toi mot ngay: tren dien thoai bam nhanh hon mo bang chon
     ngay, va khong dinh loi bang chon ngay lam trang bi ve lai. */
  var html = '<div class="card" style="padding:12px 14px;display:flex;flex-direction:row;align-items:center;gap:8px">' +
    '<button class="btn gh" id="vdLui" aria-label="Ngày trước" style="margin:0;width:auto;padding:8px 13px;flex:0 0 auto">◀</button>' +
    '<input type="date" class="hin" id="vdDate" value="' + vdNgay + '" style="flex:1;margin:0;min-width:0">' +
    '<button class="btn gh" id="vdToi" aria-label="Ngày sau" style="margin:0;width:auto;padding:8px 13px;flex:0 0 auto">▸</button></div>';
  if (isSales() || vdLaKeToan()) html += '<button class="btn gh" id="vdDongBo" style="margin:0 0 10px">🔄 Kéo đơn ngày ' + vdNgay.split('-').reverse().join('/') + '</button>';
  var ICON = VD_TT_ICON;
  /* THU TU LOC, doi cho la sai so tren tab: o tim truoc, roi tab, roi chip.
     So deo tren tab phai tinh tren tap DA TIM nhung CHUA vao tab, co vay
     nhin hang tab moi biet don minh go dang nam o tab nao. */
  var dsTho = ds;
  var dsTim = vdLocTim(dsTho);
  if (!vdTab) vdTab = vdTabMacDinh(dsTim);
  html += '<div class="card" style="padding:8px 10px">' + srchBox('vdQ', 'Tìm mã đơn, khách, số điện thoại, địa chỉ, món...', vdTim) + '</div>';
  html += vdTabHtml(dsTim);
  var dsTab = dsTim.filter(vdTabTim(vdTab).loc);
  html += vdChipsHtml(dsTab);
  ds = vdSapXep(vdLocRa(dsTab));
  html += vdKhoiTong(ds, vdNhanLoc(dsTab));
  if (chonMode) html += '<div class="sec" style="color:#0369a1">' + (window.vdChonDe === 'in' ? 'ĐANG CHỌN ĐƠN ĐỂ IN' : 'ĐANG GỘP CHUYẾN') + ' - BẤM VÀO TỪNG ĐƠN ĐỂ CHỌN</div>';
  else html += '<div class="sec">' + ds.length + ' vận đơn · bấm vào để xử lý</div>';
  html += '<div class="card">';
  if (!dsTho.length) html += '<div class="emp" style="padding:24px"><div class="e1">🛵</div><div>Chưa có vận đơn nào cho ngày này.</div></div>';
  else if (!ds.length) {
    /* CAI BAY LON NHAT CUA TAB CONG O TIM: go dung ten khach, ra khong co
       gi, vi don do nam o tab khac. Khong noi ra thi nguoi ta ket luan la
       mat don. Nen o day chi thang sang tab dang giu no, bam mot cai la
       qua. */
    var goiY = vdNhomTab().filter(function (t) {
      return t.k !== vdTab && t.k !== 'tat_ca' && dsTim.filter(t.loc).length;
    });
    html += '<div class="emp" style="padding:24px"><div class="e1">' + (goiY.length ? '🔎' : '✅') + '</div><div>' +
      (String(vdTim || '').trim()
        ? 'Không có đơn nào khớp <b>' + h(vdTim) + '</b> trong tab <b>' + h(vdTabTim(vdTab).nhan) + '</b>.'
        : 'Không có đơn nào thuộc nhóm <b>' + h(vdNhanLoc(dsTab)) + '</b>.') + '</div></div>';
    if (goiY.length) {
      html += '<div style="display:flex;gap:7px;flex-wrap:wrap;padding:0 14px 16px;justify-content:center">' +
        goiY.map(function (t) {
          return posChipNut('data-vdtab="' + t.k + '"', t.nhan + ' · ' + dsTim.filter(t.loc).length + ' đơn', false, false, t.mau);
        }).join('') + '</div>';
    }
  }
  ds.forEach(function (r) {
    var daChon = chonMode && window.vdChon[r.name];
    /* Trang thai da co chip mau ben duoi nen bo khoi dong chu xam nay. */
    var d2 = (r.tag_gio ? '\u{1F552} ' + h(r.tag_gio) + ' · ' : (r.gio_giao ? r.gio_giao + ' · ' : '')) + (r.phuong ? h(vdPhuongNgan(r.phuong)) + ' · ' : '') + h(r.kenh) + (r.shipper ? ' · ' + h(vdTen(r.shipper)) : '') + (r.diem_pickup ? ' · 🏬 ' + h(vdDiemNgan(r.diem_pickup)) : '') + (r.chuyen ? ' · 🧺' + h(r.chuyen) : '');
    /* Ten mon rut gon: mon dau + "còn N món". Ten day du xem trong chi tiet. */
    var mon1 = r.mon_chinh ? (h(r.mon_chinh) + (r.so_mon > 1 ? ' · còn ' + (r.so_mon - 1) + ' món' : '')) : h(r.mon_tat || '');
    var oAnh = daChon ? '☑️'
      : (r.anh ? '<img src="' + h(r.anh) + '" alt="" style="width:100%;height:100%;object-fit:cover;border-radius:13px;display:block" onerror="this.style.display=\'none\'">'
              : (ICON[r.trang_thai] || '📦'));
    html += '<div class="hub vdhub' + vdNhay(r.xn) + '" data-vd="' + h(r.name) + '" data-tt="' + h(r.trang_thai) + '"' + (daChon ? ' style="background:#dbeafe"' : '') + '><div class="hi" style="overflow:hidden">' + oAnh + '</div>' +
      '<div class="ht"><div class="h1">' + (r.ma_don ? '#' + h(r.ma_don) + ' · ' : '') + h(r.khach || 'Khách lẻ') + '</div>' +
      '<div class="h2">' + d2 + '</div>' +
      /* Don dieu chuyen phai thay CA HAI dau. Ban cu chi in mot dong dia
         chi, ma dia chi do la noi GIAO, nen shipper khong biet di lay o dau. */
      (r.la_dieu_chuyen
        ? '<div class="h2">📤 Lấy: ' + h((r.dia_chi_lay || '').slice(0, 60)) + '</div>' +
          '<div class="h2">📥 Giao: ' + h((r.dia_chi || '').slice(0, 60)) + '</div>'
        : '<div class="h2">' + h((r.dia_chi || '').slice(0, 70)) + '</div>') +
      vdChipXn(r.xn, 1) + (mon1 ? '<div class="h2" style="color:#7a5b2e">🎂 ' + mon1 + '</div>' : '') + vdHuyHieu(r) + '</div>' +
      '<div class="vdnut" style="display:flex;flex-direction:column;align-items:flex-end;gap:6px;flex:0 0 auto">'
      + (r.tien_thu_ho ? '<b class="vdcod" style="white-space:nowrap;font-size:13px">COD ' + money(r.tien_thu_ho) + '</b>' : '')
      + vdNutDong(r, chonMode) + '</div></div>';
  });
  html += '</div>';
  var foot = '';
  if (chonMode) {
    foot = '<div style="display:flex;gap:10px"><button class="btn" id="vdGan" style="flex:2">'
      + (window.vdChonDe === 'in' ? '🖨️ In ' : '✅ Gán ') + Object.keys(window.vdChon).length + ' đơn</button>'
      + '<button class="btn gh" id="vdThoi" style="flex:1">✖ Thôi</button></div>';
  } else {
    var nutF = [];
    if (isSales()) nutF.push('<button class="btn gh" id="vdGop" style="flex:1">🧺 Gộp chuyến</button>');
    if (isSales()) nutF.push('<button class="btn gh" id="vdTuyen" style="flex:1">🧭 Xếp tuyến</button>');
    nutF.push('<button class="btn gh" id="vdIn" style="flex:1">🖨️ In đơn</button>');
    if (vdLaShipper() && !isSales()) nutF.push('<button class="btn gh" id="vdDuong" style="flex:1">🗺️ Chỉ đường</button>');
    if (isSales() || vdLaKeToan()) nutF.push('<button class="btn gh" id="vdCod" style="flex:1">💵 Đối soát COD</button>');
    /* v617: từ 4 nút trở lên xếp lưới 2 cột, chữ trên nút không bị bẻ đôi
       ("Gộp / chuyến", "Đối / soát / COD" ở ảnh chụp 28/10/2026). */
    if (nutF.length) foot = '<div class="vdfoot" style="display:' + (nutF.length > 3 ? 'grid;grid-template-columns:1fr 1fr' : 'flex') + ';gap:8px">' + nutF.join('') + '</div>';
  }
  var b = frame('Vận đơn', html, Object.assign({ action: '➕', onAction: function () { go(scrVdTao); } }, foot ? { footer: foot } : {}));
  var di = document.getElementById('vdDate');
  if (di) di.onchange = function () { if (di.value) { vdNgay = di.value; go(scrVanDon, true); } };
  function vdDoiNgay(buoc) {
    var t = new Date((vdNgay || today()) + 'T00:00:00');
    t.setDate(t.getDate() + buoc);
    vdNgay = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0');
    go(scrVanDon, true);
  }
  var bLui = document.getElementById('vdLui'); if (bLui) bLui.onclick = function () { vdDoiNgay(-1); };
  var bToi = document.getElementById('vdToi'); if (bToi) bToi.onclick = function () { vdDoiNgay(1); };
  vdGanChips();
  var oq = document.getElementById('vdQ');
  if (oq) {
    var hen = null;
    oq.oninput = function () {
      vdTim = oq.value;
      clearTimeout(hen);
      hen = setTimeout(function () {
        vdVeSuong = 1;
        go(scrVanDon, true);
      }, 220);
    };
  }
  var btq = document.getElementById('vdTuyen'); if (btq) btq.onclick = function () { go(scrVdTuyen, true); };
  var bcd = document.getElementById('vdDuong'); if (bcd) bcd.onclick = vdChiDuongToi;
  var db = document.getElementById('vdDongBo');
    if (db) db.onclick = async function () { if (await vdDongBoNgay(vdNgay)) go(scrVanDon, true); };
  var gp = document.getElementById('vdGop');
  /* Gop chuyen la viec PHAN CONG, nen nhay thang ve tab Can phan cong. Dung
     o tab Da giao ma bam Gop chuyen thi bam vao don nao cung bi tu choi. */
  if (gp) gp.onclick = function () { window.vdChon = {}; window.vdChonDe = 'gan'; vdTab = 'cho_gan'; go(scrVanDon, true); };
  var bin = document.getElementById('vdIn');
  if (bin) bin.onclick = function () { window.vdChon = {}; window.vdChonDe = 'in'; go(scrVanDon, true); };
  var cod = document.getElementById('vdCod');
  if (cod) cod.onclick = function () { go(scrVdCod); };
  var th = document.getElementById('vdThoi');
  if (th) th.onclick = function () { window.vdChon = null; go(scrVanDon, true); };
  var gan = document.getElementById('vdGan');
  if (gan) gan.onclick = async function () {
    var names = Object.keys(window.vdChon || {});
    if (window.vdChonDe === 'in') {
      if (!names.length) return toast('Chưa chọn đơn nào để in.');
      window.vdChon = null; window.vdChonDe = null;
      await vdInPhieu(names);
      go(scrVanDon, true);
      return;
    }
    if (!names.length) return toast('Chưa chọn đơn nào, bấm vào các đơn cần gộp trước.');
    var thayN = {};
    (vdDs || []).forEach(function (x) { if (names.indexOf(x.name) >= 0) thayN[x.name] = vdThay(x); });
    await vdGopChuyen(names, vdNgay, function () { window.vdChon = null; go(scrVanDon, true); }, thayN);
  };
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-vd]'); if (!r) return;
    var nutN = e.target.closest('[data-di],[data-pc]');
    if (nutN && !window.vdChon) {
      e.stopPropagation();
      if (nutN.hasAttribute('data-di')) { vdMoDuong(nutN.getAttribute('data-di')); return; }
      vdChonShipper(r.getAttribute('data-vd'));
      return;
    }
    var nm = r.getAttribute('data-vd');
    if (window.vdChon) {
      var tt = r.getAttribute('data-tt');
      if (tt !== 'Chờ giao' && tt !== 'Đang giao') return toast('Đơn ' + tt + ' không gộp chuyến được.');
      if (window.vdChon[nm]) { delete window.vdChon[nm]; r.style.background = ''; r.querySelector('.hi').textContent = '📦'; }
      else { window.vdChon[nm] = 1; r.style.background = '#dbeafe'; r.querySelector('.hi').textContent = '☑️'; }
      var g2 = document.getElementById('vdGan');
      if (g2) g2.textContent = (window.vdChonDe === 'in' ? '🖨️ In ' : '✅ Gán ') + Object.keys(window.vdChon).length + ' đơn';
      return;
    }
    go(function () { return scrVdView(nm); });
  });
}

/* v1097 chống phân công đè (anh Việt 27/12/2026): gửi kèm ai đang giữ đơn theo màn này. Máy chủ thấy
   người khác vừa đổi thì chưa ghi, trả về ai đang giữ; hỏi lại rồi gửi lần hai với giá trị vừa đọc.
   Trả null khi người bấm chọn giữ nguyên. Mọi đường phân công, gộp chuyến, gọi xe đi qua đây. */
var VD_O_THAY = ['shipper', 'kenh', 'diem_pickup', 'trang_thai', 'chuyen', 'booking_id'];
function vdThay(d) {
  if (!d || !d.trang_thai) return null;
  var o = {};
  VD_O_THAY.forEach(function (k) { o[k] = d[k] || ''; });
  return o;
}
function vdHoiXungDot(ds) {
  return confirmSheet(ds.length > 1 ? ds.length + ' đơn vừa có người khác đổi' : 'Đơn vừa có người khác đổi',
    ds.slice(0, 6).map(function (x) { return x.ten + '\n' + x.nay; }).join('\n\n') + (ds.length > 6 ? '\n\nvà ' + (ds.length - 6) + ' đơn nữa' : '') +
    '\n\nVẫn đổi theo lựa chọn của bạn?', 'Vẫn đổi');
}
async function vdGoiThay(ham, ts, thay) {
  for (;;) {
    var kq = await api(ham, thay ? Object.assign({}, ts, { thay: JSON.stringify(thay) }) : ts);
    if (!kq || !kq.xung_dot) return kq || {};
    busy(false);
    if (!await vdHoiXungDot(kq.xung_dot)) return null;
    busy(true);
    thay = kq.thay;
  }
}
/* Đơn chưa trả tiền mà cũng không thu hộ: nhắc một câu trước khi giao, không chặn. */
function vdHoiChuaTra(ds) {
  if (!ds.length) return Promise.resolve(true);
  return confirmSheet(ds.length > 1 ? ds.length + ' đơn chưa trả tiền' : 'Đơn chưa trả tiền',
    ds.slice(0, 6).join('\n') + (ds.length > 6 ? '\nvà ' + (ds.length - 6) + ' đơn nữa' : '') + '\n\nKhách chưa chuyển khoản, đơn cũng không ghi thu tiền khi giao. Giao đi là chưa có khoản nào để thu.', 'Vẫn giao');
}
/* Ghi chú của đơn đã tách phần (máy chủ: ghi_chu_don.ghep), mỗi phần một hàng: chip nói là gì, chữ đứng thẳng cột bên phải
   (anh Việt 30/12/2026: "Lời chúc thì em tách chip ra chứ nhìn cho khoa học"). Thẻ đơn, bảng xem đơn, bảng Kiểm hộp cùng gọi.
   gon: số dòng tối đa của chữ, 0 là hiện đủ. */
var VD_GC_MAU = { chuc: ['#efe9fe', '#5b21b6'], thiep: ['#fdf0f6', '#9d174d'], do: ['#fee4e2', '#b42318'], tang: ['#dcfae6', '#05603a'], ghi: ['#eceff3', '#344054'] };
function vdGcHang(k, chip, chu, gon, dam) {
  var m = VD_GC_MAU[k];
  return '<div data-gc="' + k + '" style="display:flex;flex-direction:row;align-items:flex-start;gap:8px;margin-top:5px">' +
    '<span style="flex:none;box-sizing:border-box;min-width:86px;text-align:center;background:' + m[0] + ';color:' + m[1] + ';border-radius:8px;padding:2px 8px;font-size:13px;font-weight:700;line-height:1.45;white-space:nowrap">' + h(chip) + '</span>' +
    (chu ? '<span style="flex:1;min-width:0;font-size:14px;line-height:1.5;color:' + (dam ? m[1] : '#1d2939') + ';font-weight:' + (dam ? 700 : 400) + ';overflow-wrap:anywhere;white-space:pre-line">' +
      (gon ? '<span style="display:-webkit-box;-webkit-line-clamp:' + gon + ';-webkit-box-orient:vertical;overflow:hidden">' + h(chu) + '</span>' : h(chu)) + '</span>' : '') + '</div>';
}
/* Số lượng ghi bằng chữ ở mọi chỗ của màn Đơn hàng (anh Việt 30/12/2026: "Cái x2 x1 khó hiểu"). */
/* Đơn event đặt số lẻ, đơn vị khác cái (1,5 kg) thì hiện đúng như đơn. */
function vdSoLuong(n) { return String(Math.round((Number(n) || 0) * 1000) / 1000).replace('.', ','); }
function vdSl(n, dvt) { return vdSoLuong(n) + ' ' + (dvt || 'cái'); }
/* Đồ kèm: mỗi món một dòng, không nối bằng dấu phẩy (anh Việt 30/12/2026: "Đồ kèm cũng chia dòng ra chứ đừng gộp").
   ds: [{ten, sl}], sl bỏ trống khi số đã nằm trong chữ khách ghi. gon: thẻ đơn quá năm món thì hiện bốn dòng, còn lại đếm số. */
function vdGcKem(chip, ds, gon) {
  var m = VD_GC_MAU.ghi, hien = gon && ds.length > 5 ? ds.slice(0, 4) : ds;
  return '<div data-gc="ghi" style="display:flex;flex-direction:row;align-items:flex-start;gap:8px;margin-top:5px">' +
    '<span style="flex:none;box-sizing:border-box;min-width:86px;text-align:center;background:' + m[0] + ';color:' + m[1] + ';border-radius:8px;padding:2px 8px;font-size:13px;font-weight:700;line-height:1.45;white-space:nowrap">' + h(chip) + '</span>' +
    '<span style="flex:1;min-width:0;font-size:14px;line-height:1.5;color:#1d2939">' + hien.map(function (x, i) {
      return '<span data-gckem style="display:flex;flex-direction:row;align-items:baseline;gap:10px;' + (i ? 'margin-top:4px;padding-top:4px;border-top:1px solid #eaecf0' : '') + '"><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(x.ten) + '</span>' +
        (x.sl === undefined ? '' : '<b style="flex:none;white-space:nowrap">' + vdSl(x.sl) + '</b>') + '</span>';
    }).join('') + (ds.length > hien.length ? '<span style="display:block;margin-top:4px;color:#475467;font-size:13.5px">và ' + (ds.length - hien.length) + ' món nữa, bấm để xem đủ</span>' : '') + '</span></div>';
}
/* Phần của một chiếc bánh. ten: ghi tên bánh đứng đầu khi ghi chú không nằm ngay dưới đúng bánh đó. */
function vdGcBanh(b, gon, ten) {
  var tb = [b.ten, b.co].filter(Boolean).join(' ');
  return (ten && tb ? vdGcHang('ghi', 'Cho bánh', tb, gon, 1) : b.lech_co ? vdGcHang('do', 'Ghi chú cỡ', b.co, gon, 1) : '') + (b.sl > 1 ? vdGcHang('ghi', 'Áp cho', vdSl(b.sl) + ' giống nhau', '', 1) : '') +
    (b.mau ? vdGcHang('ghi', 'Màu bánh', b.mau, gon, 1) : '') +
    (b.chuc ? vdGcHang('chuc', 'Lời chúc', b.chuc, gon && 3, 1) : '') + (b.khong_co ? vdGcHang('ghi', 'Không cắm cờ', '') : '') +
    (b.thiep || []).map(function (t) {
      var nho = t.loai === 'Thiệp nhỏ' || t.loai === 'Thiệp', loai = nho ? '' : t.loai.replace(/^Thiệp\s*/, '');
      return vdGcHang('thiep', nho ? t.loai : 'Thiệp', (loai ? loai.charAt(0).toUpperCase() + loai.slice(1) + ': ' : '') + (t.trang ? 'Để trắng' : t.chu || 'Chưa có chữ'), gon && 2);
    }).join('') + ((b.kem || []).length ? vdGcKem('Kèm', b.kem, gon) : '');
}
/* Phần chung của cả đơn. Dị ứng đứng đầu, có ở mọi nơi hiện đơn. */
function vdGcDau(gc) { return (gc.di_ung ? vdGcHang('do', 'Dị ứng', gc.di_ung, 0, 1) : '') + (gc.khong_co ? vdGcHang('ghi', 'Không cắm cờ', '') : ''); }
function vdGcCuoi(gc, gon) {
  return (gc.tang ? vdGcHang('tang', 'Bánh tặng', 'Không kèm hoá đơn', gon) : '') + (gc.con ? vdGcHang('ghi', 'Ghi chú', gc.con, gon && 3) : '') +
    (gc.hd ? vdGcHang('ghi', 'Hoá đơn', gc.hd, gon && 1) : '');
}
/* Cả khối cho nơi xem đủ. Đơn nhiều loại bánh (nhieu) hay nhiều chiếc có ghi chú thì mỗi phần ghi rõ tên bánh. */
function vdGcDu(gc) {
  var ds = gc.banh || [], ten = gc.nhieu || ds.length > 1 || ds.some(function (b) { return b.ten && (b.o === null || b.o === undefined); });
  return vdGcDau(gc) + ds.map(function (b, i) { return (i ? '<div style="height:8px"></div>' : '') + vdGcBanh(b, 0, ten); }).join('') + vdGcCuoi(gc, 0);
}
/* Khối đối chiếu: món, lời chúc, bốn số cuối. Dùng lúc trao bánh cho khách và lúc kiểm hộp.
   o: {khach, ma, sdt, loi_chuc, mon: [{ten, sl, anh}]}. tich: mỗi dòng là một ô phải tích. */
function vdKhoiDoiChieu(o, tich) {
  var so = String(o.sdt || '').replace(/\D/g, '').slice(-4), i = 0;
  var dong = function (giua, dau) {
    return '<div ' + (tich ? 'data-dctich="' + (i++) + '" role="checkbox" aria-checked="false" tabindex="0" data-phim="1" ' : '') +
      'style="display:flex;flex-direction:row;align-items:center;gap:10px;padding:9px 0;border-top:1px solid #eaecf0;min-height:48px;font-size:15.5px' + (tich ? ';cursor:pointer' : '') + '">' +
      (tich ? '<span data-dco aria-hidden="true" style="flex:none;font-size:19px">⬜</span>' : '') + (dau || '') + giua + '</div>';
  };
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 10px;margin-bottom:8px">' + sddMa(o.ma) + '<b style="font-size:16px">' + h(o.khach || 'Khách') + '</b></div>' +
    (tich ? '' : '<div style="font-size:15px;line-height:1.5;padding:9px 0">' + (so ? 'Hỏi khách bốn số cuối điện thoại: <b data-dcso style="font-size:18px;letter-spacing:1px">' + so + '</b>' : 'Đơn không có số điện thoại: hỏi khách tên và món đã đặt.') + '</div>') +
    ((o.mon || []).map(function (m) { return dong('<span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(m.ten || '') + '</span><b style="flex:none">' + vdSl(m.sl) + '</b>', anhMon(m.anh || '')); }).join('') ||
      dong('<span style="flex:1;min-width:0">Đơn chưa có danh sách món, xem lại đơn gốc.</span>')) +
    dong('<span style="flex:1;min-width:0;overflow-wrap:anywhere">' + (o.gc && vdGcDu(o.gc) ? vdGcDu(o.gc) : o.loi_chuc ? 'Lời chúc: <b style="color:#6d28d9">' + h(o.loi_chuc) + '</b>' : 'Không có lời chúc') + '</span>');
}
/* Đọc lại món, lời chúc ngay lúc mở bảng đối chiếu: đơn có thể vừa đổi sau khi màn hiện ra.
   Lời chúc theo luật chung của sổ đơn: vận đơn thắng khi có giá trị, đơn gốc bù chỗ trống (o.vd: o đã lấy từ vận đơn).
   Trả kèm dau là dấu của đúng nội dung sẽ hiện, để lúc lưu máy chủ biết đã đối chiếu bản nào. */
async function vdDocHop(o) {
  busy(true);
  try {
    var m = await api('vagabond.van_don.dau_chong_nham', { name: o.name });
    return Object.assign({}, o, { mon: (m.mon || []).length ? m.mon : o.mon, loi_chuc: m.loi_chuc || (o.vd ? '' : o.loi_chuc), gc: m.loi_chuc ? m.gc : o.vd ? null : o.gc, dau: m.dau_hop });
  } finally { busy(false); }
}
/* Trước khi ghi Khách đã lấy: đối chiếu để không trao nhầm hộp cho khách trùng tên. Trả true là đúng khách, đúng hộp. */
async function vdHoiTrao(o) {
  try { o = await vdDocHop(o); } catch (e) {} /* đọc hỏng thì đối chiếu bằng nội dung đang có, không giữ khách chờ */
  return new Promise(function (xong) {
    var ov = sddSheet('<div style="font-size:18px;font-weight:800;margin-bottom:10px">Trao đúng bánh cho đúng khách</div>' + vdKhoiDoiChieu(o) +
      '<button class="btn" type="button" data-dcok style="margin:14px 0 0;min-height:48px">Đúng rồi, khách đã lấy</button>' +
      '<button class="btn gh" type="button" data-dcthoi style="margin:8px 0 0;min-height:48px">Chưa trao</button>');
    ov.addEventListener('click', function (e) {
      var ok = !!e.target.closest('[data-dcok]');
      if (!ok && !e.target.closest('[data-dcthoi]') && e.target !== ov) return;
      if (ov.parentNode) ov.remove();
      xong(ok);
    });
  });
}
/* Kiểm hộp trước khi rời tiệm: tích từng món, lời chúc rồi chụp một ảnh. boQua: chữ của nút đi tiếp không kiểm (chỉ nhắc, không chặn).
   xong(k): 'da' đã lưu ảnh, 'bo' bấm bỏ qua. */
async function vdKiemHop(o, xong, boQua) {
  try { o = await vdDocHop(o); }
  catch (e) { baoTin((e && e.message) || 'Chưa đọc được đơn, thử lại.'); if (boQua) xong('bo'); return; }
  var ov = sddSheet('<div style="font-size:18px;font-weight:800">Kiểm hộp trước khi rời tiệm</div>' +
    '<div style="font-size:14px;color:#475467;line-height:1.5;margin:4px 0 10px">Mở hộp, tích từng dòng đúng với bánh, rồi chụp một ảnh.</div>' + vdKhoiDoiChieu(o, 1) +
    '<button class="btn" type="button" data-hopanh style="margin:14px 0 0;min-height:48px"></button>' +
    (boQua ? '<button class="btn gh" type="button" data-hopbo style="margin:8px 0 0;min-height:48px">' + h(boQua) + '</button>' : ''));
  var nut = ov.querySelector('[data-hopanh]'), dong = Array.prototype.slice.call(ov.querySelectorAll('[data-dctich]')), da = {};
  function con() { return dong.length - Object.keys(da).length; }
  function ve() { nut.textContent = con() ? 'Còn ' + con() + ' dòng chưa tích' : '📷 Chụp ảnh hộp và lưu'; }
  ve();
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-dctich]');
    if (t) {
      var k = t.getAttribute('data-dctich');
      if (da[k]) delete da[k]; else da[k] = 1;
      t.setAttribute('aria-checked', da[k] ? 'true' : 'false');
      t.querySelector('[data-dco]').textContent = da[k] ? '☑️' : '⬜';
      return ve();
    }
    if (e.target.closest('[data-hopbo]')) { ov.remove(); return xong('bo'); }
    if (!e.target.closest('[data-hopanh]')) return;
    if (con()) return toast('Đối chiếu và tích đủ các dòng trước khi chụp ảnh.', 3500);
    vdChupAnh(async function (blob) {
      busy(true);
      try {
        var url = await vdUpload(blob, 'Van Don', o.name, 'anh_kiem_hop');
        var kq = await api('vagabond.van_don.kiem_hop', { name: o.name, file_url: url, dau: o.dau });
        busy(false); ov.remove();
        if (kq && kq.doi_tiep) { toast('Món hoặc lời chúc vừa đổi. Đối chiếu lại với hộp rồi chụp ảnh.', 5000); return vdKiemHop(o, xong, boQua); }
        toast('Đã lưu ảnh kiểm hộp.', 3000);
      } catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa lưu được ảnh, chụp lại.'); }
      xong('da');
    });
  });
}
/* Đơn đổi gì sau khi phân công hoặc in phiếu: ghi cũ và mới. Sales bấm Đã báo thì hết nhắc. */
function vdKhoiDoi(x, coNut) {
  if (!x || !(x.ds || []).length) return '';
  return '<div data-vddoi style="background:#fffaeb;border:1.5px solid #fdb022;border-radius:12px;padding:11px 13px;margin:0 0 10px;font-size:14px;line-height:1.5;color:#1d2939">' +
    '<b style="color:#93370d">🔁 Đơn đã đổi sau khi ' + h(x.viec) + '</b>' +
    x.ds.map(function (d) {
      return '<div style="margin-top:6px;overflow-wrap:anywhere"><b>' + h(d.nhan) + '</b><div style="color:#667085;text-decoration:line-through">' + h(d.cu || 'Chưa có') + '</div><div>' + h(d.moi || 'Đã bỏ trống') + '</div></div>';
    }).join('') + (coNut ? '<button type="button" class="btn gh" data-dabao="' + h(x.dau) + '" style="margin:10px 0 0;min-height:44px">' + (x.viec === 'phân công' ? 'Đã báo người giao' : 'Đã sửa trên phiếu') + '</button>' : '') + '</div>';
}
/* v1309 Người giao thấy số phải thu chưa đúng. x: {tt: cho, doi, dung, luc, boi, cu} máy chủ tính (chong_nham.tien).
   sales: người xem trả lời được. */
function vdKhoiTien(x, thu, sales) {
  if (!x) return '';
  var cho = x.tt === 'cho', so = Number(thu) > 0 ? '<b>' + money(thu) + ' đ</b>' : '<b>không thu tiền khách</b>';
  return '<div data-vdtien style="background:' + (cho ? '#fffaeb;border:1.5px solid #fdb022' : '#ecfdf3;border:1.5px solid #a6f4c5') + ';border-radius:12px;padding:11px 13px;margin:0 0 10px;font-size:14px;line-height:1.5;color:#1d2939">' +
    (cho ? '<b style="color:#93370d">💰 Chờ Sales kiểm lại tiền</b><div style="margin-top:4px;overflow-wrap:anywhere">' + h(x.boi || 'Người giao') + ' báo lúc ' + h(String(x.luc).slice(11, 16)) + ' là số phải thu ' + money(x.cu) + ' đ chưa đúng.</div>' +
      (sales ? '<div style="font-size:13px;color:#475467;margin-top:6px">Khách đã trả thì mở đơn ở Đơn hàng Madeleine, ghi khách đã trả. Số trên vận đơn tự đổi theo.</div><button type="button" class="btn gh" data-tiendung style="margin:8px 0 0;min-height:44px">Đã kiểm, số đang đúng</button>' : '')
      : '<b style="color:#15803d">✅ Sales đã kiểm tiền</b><div style="margin-top:4px">' + (x.tt === 'doi' ? 'Số mới: ' + so + ' (lúc báo là ' + money(x.cu) + ' đ).' : 'Số đang đúng: ' + so + '.') + '</div>') + '</div>';
}
/* v1309 Màn con của scrVdView: chọn ngày, khung giờ để giao lại đơn không giao được. xong() chạy sau khi ghi. */
function vdHenLai(name, lyDo, xong) {
  var nay = today(), gio = '';
  var ov = sddSheet('<div style="font-size:18px;font-weight:800;margin-bottom:6px">Hẹn giao lại</div>' +
    (lyDo ? '<div style="font-size:14px;color:#b42318;line-height:1.5;margin-bottom:10px;overflow-wrap:anywhere">Lần trước: ' + h(lyDo) + '</div>' : '') +
    '<label for="vdHlNgay" style="display:block;font-size:14px;font-weight:700;margin-bottom:6px">Ngày giao lại</label><input id="vdHlNgay" type="date" class="hin" min="' + nay + '" value="' + nay + '">' +
    '<div style="font-size:14px;font-weight:700;margin:14px 0 6px">Khung giờ</div><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px">' +
    VD_KHUNG_GIO.map(function (g) { return '<button type="button" data-hlgio="' + g + '" aria-pressed="false" style="min-height:44px;border-radius:10px;border:1.5px solid #cfd6de;background:#fff;color:#0b2a33;font:inherit;font-size:14px;font-weight:700;padding:0 4px">' + g + '</button>'; }).join('') + '</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5;margin-top:12px">Đơn đổi sang ngày này và về Cần phân công, người giao cũ được gỡ. Cần bánh mới thì báo Bếp.</div>' +
    '<button class="btn" type="button" data-hlok style="margin:12px 0 0;min-height:48px">Hẹn giao lại</button><button class="btn gh" type="button" data-hlthoi style="margin:8px 0 0;min-height:48px">Để sau</button>');
  ov.addEventListener('click', async function (e) {
    var g = e.target.closest('[data-hlgio]');
    if (g) {
      gio = g.getAttribute('data-hlgio');
      ov.querySelectorAll('[data-hlgio]').forEach(function (b) { var on = b === g; b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.style.background = on ? '#0b2a33' : '#fff'; b.style.color = on ? '#fff' : '#0b2a33'; });
      return;
    }
    if (e.target.closest('[data-hlthoi]')) return ov.remove();
    if (!e.target.closest('[data-hlok]')) return;
    var ngay = ov.querySelector('#vdHlNgay').value;
    if (!ngay) return toast('Chọn ngày giao lại.');
    if (!gio) return toast('Chọn khung giờ giao lại.');
    busy(true);
    try { await api('vagabond.van_don.hen_giao_lai', { name: name, ngay: ngay, khung_gio: gio }); } catch (er) { busy(false); return baoTin(errMsg(er)); }
    busy(false);
    ov.remove();
    toast('Đã hẹn giao lại. Đơn về Cần phân công.', 3500);
    xong();
  });
}
/* Khách xác nhận trước khi giao. x là ô xn máy chủ tính (hoi_truoc_giao_thuan.kem_xn), màn không tự suy. */
var VD_XN = {
  dung_gio: ['#15803d', '✅ Khách đồng ý giao'], nguoi_khac: ['#15803d', '✅ Nhờ nhận hộ'], da_xep: ['#15803d', '✅ Đã báo lại khách'],
  da_hoi: ['#a16207', '⏳ Chưa trả lời'], khong_nhan: ['#a16207', '📞 Cần gọi khách'], xin_doi: ['#b42318', '🔁 Khách xin đổi']
};
/* THUẦN: các dấu [màu, chữ] của một đơn, dùng chung cho Vận đơn và Đơn hàng. */
function vdDauXn(x) {
  var t = [];
  if (x && VD_XN[x.k]) t.push(x.k === 'xin_doi' && x.chu ? [VD_XN.xin_doi[0], '🔁 ' + h(x.chu)] : VD_XN[x.k]);
  if (x && x.thieu_sdt) t.push(['#b42318', '📞 Thiếu số ĐT']);
  if (x && x.thieu_dat) t.push(['#b42318', '🎁 Chỉ có số nhận']);
  return t;
}
/* Hàng chip nằm ngay trên danh sách món, Sales và nhân viên giao hàng đều thấy (anh Việt 28/12/2026). */
/* ds: thẻ trong danh sách thì ghi luôn khách muốn đổi gì (tối đa ba dòng), khỏi mở đơn mới biết (anh Việt 01/01/2027). */
function vdChipXn(x, ds) {
  var nen = { '#15803d': '#ecfdf3;border:1px solid #a6f4c5', '#a16207': '#fffaeb;border:1px solid #fedf89', '#b42318': '#fef3f2;border:1px solid #fecdca' };
  var t = vdDauXn(x).map(function (d) {
    return '<span' + (x && x.k === 'xin_doi' && d[1].indexOf('🔁') === 0 ? ' data-xdlac' : '') + ' style="display:inline-block;background:' + nen[d[0]] + ';color:' + d[0] + ';border-radius:999px;padding:3px 10px;font-size:13px;font-weight:700;line-height:18px;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere">' + d[1] + '</span>';
  }).join('');
  var nd = ds && x && x.k === 'xin_doi' ? String(x.nd || '').trim() : '';
  return t ? '<div data-chipxn style="display:flex;flex-direction:row;flex-wrap:wrap;gap:5px;margin:6px 0 4px">' + t + '</div>' +
    (nd ? '<div data-xdnd style="font-size:14px;font-weight:700;line-height:1.4;color:#912018;margin:0 0 4px;white-space:pre-line;overflow:hidden;overflow-wrap:anywhere;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3">' + h(nd) + '</div>' : '') : '';
}
/* Lớp nhấp nháy của ô đơn khách đang xin đổi. Sales bấm Đã báo lại khách, hoặc đơn giao xong, thì máy chủ thôi trả xin_doi. */
function vdNhay(x) { return x && x.k === 'xin_doi' ? ' xd-nhay' : ''; }
function vdCanGoi(x) { return !!x && (x.k === 'da_hoi' || x.k === 'khong_nhan'); }
/* Khối trong chi tiết đơn: khách xin đổi gì, ai nhận hộ. coNut: Sales có nút Đã báo lại khách. */
function vdKhoiXn(x, coNut) {
  if (x && x.thieu_dat) return '<div data-vdxn style="background:#fffaeb;border:1.5px solid #fdb022;border-radius:12px;padding:11px 13px;margin:0 0 10px;font-size:14px;line-height:1.5;color:#1d2939"><b style="color:#93370d">🎁 Đơn chỉ có số người nhận</b><div style="margin-top:4px">Bánh có thể là quà tặng. Xin số người đặt rồi ghi vào đơn, đừng gọi người nhận để xác nhận trước.</div></div>';
  if (!x || (x.k !== 'xin_doi' && x.k !== 'nguoi_khac')) return '';
  var doi = x.k === 'xin_doi';
  return '<div data-vdxn style="background:' + (doi ? '#fef3f2;border:1.5px solid #fda29b' : '#ecfdf3;border:1.5px solid #a6f4c5') + ';border-radius:12px;padding:11px 13px;margin:0 0 10px;font-size:14px;line-height:1.5;color:#1d2939">' +
    (doi ? '<b style="color:#b42318">🔁 ' + h(x.chu || 'Khách xin đổi giờ hoặc địa chỉ') + '</b><div style="margin-top:4px;white-space:pre-wrap;overflow-wrap:anywhere">' + h(x.nd) + '</div>' +
      (coNut ? '<div style="font-size:13px;color:#475467;margin-top:6px">Đổi được thì sửa giờ, địa chỉ trên đơn. Gọi hoặc nhắn cho khách xong thì bấm nút này, ô đơn hết nhấp nháy.</div><button type="button" class="btn gh" data-xnxong="' + h(x.luc) + '" style="margin:8px 0 0;min-height:44px">Đã báo lại khách</button>' : '')
      : '<b style="color:#15803d">✅ Người khác nhận bánh</b><div style="margin-top:4px;overflow-wrap:anywhere"><b>' + h(x.ten) + '</b> · <a href="tel:' + h(x.sdt) + '" style="display:inline-block;min-height:44px;line-height:44px;font-size:15px">' + h(x.sdt) + '</a></div>') + '</div>';
}
async function vdXnXong(name, luc, xong) {
  busy(true);
  try {
    var kq = await api('vagabond.hoi_truoc_giao.da_sap_xep', { name: name, luc: luc });
    busy(false);
    toast(kq && kq.doi_tiep ? 'Khách vừa trả lời lại. Xem câu trả lời mới.' : 'Đã ghi: khách đã được báo lại.', 4000);
  } catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa ghi được'); }
  xong();
}
async function vdDaBao(name, dau, xong) {
  busy(true);
  try {
    var kq = await api('vagabond.van_don.da_bao_doi', { name: name, dau: dau });
    busy(false);
    toast(kq && kq.doi_tiep ? 'Đơn vừa đổi thêm lần nữa. Xem lại thay đổi mới rồi báo người giao.' : 'Đã ghi: người giao biết thay đổi này.', 4500);
  } catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa ghi được'); }
  xong();
}
/* Gộp nhiều vận đơn vào chuyến của một người giao. thay: {vận đơn: ai đang giữ}. xong: vẽ lại màn đã gọi (Đơn hàng hoặc Vận đơn). */
async function vdGopChuyen(names, ngay, xong, thay) {
  var ships;
  try { ships = await api('vagabond.van_don.ds_shipper', {}); } catch (er) { return baoTin((er && er.message) || 'Lỗi'); }
  if (!ships.length) return baoTin('Chưa có tài khoản nhân viên giao hàng nào. Báo quản trị hệ thống tạo tài khoản trước.');
  var chot = async function (nguoi, chuyen) {
    busy(true);
    try {
      var kq = await vdGoiThay('vagabond.van_don.gop_chuyen', { names: JSON.stringify(names), shipper: nguoi, chuyen: chuyen || '' }, thay);
      busy(false);
      if (!kq) { toast('Chưa gộp đơn nào.'); return xong(); }
      toast('Đã gộp ' + kq.so_don + ' đơn vào chuyến ' + kq.chuyen + (kq.bo_qua && kq.bo_qua.length ? ' · bỏ qua: ' + kq.bo_qua.join(', ') : ''), 4500);
    } catch (er) { busy(false); return baoTin((er && er.message) || 'Gộp lỗi'); }
    xong();
  };
  sheet('Giao chuyến cho ai?', ships.map(function (s) { return { value: s.user, label: s.ten, icon: '🛵' }; }), null, async function (o) {
    var chay = [];
    try { chay = (await api('vagabond.van_don.chuyen_dang_chay', { ngay: ngay })).filter(function (x) { return x.shipper === o.value; }); } catch (er) {}
    if (!chay.length) return chot(o.value, '');
    sheet('Chuyến mới hay chèn vào chuyến đang chạy?', [{ value: '', label: 'Chuyến mới', icon: '🆕' }].concat(chay.map(function (x) { return { value: x.chuyen, label: 'Chèn vào ' + x.chuyen + ' (' + x.so_don + ' đơn đang chạy)', icon: '➕' }; })), null, function (o2) { chot(o.value, o2.value); });
  }, ships.length > 8 ? 'tim' : 0);
}
/* Kéo đơn của một ngày về và nói rõ kết quả, dùng chung cho màn Đơn hàng và Vận đơn. */
async function vdDongBoNgay(ngay) {
  busy(true);
  try {
    var kq = await api('vagabond.van_don.dong_bo_pancake', { ngay: ngay });
    busy(false);
    var dc = kq.doi_chieu || {};
    if ((kq.loi && kq.loi.length) || (dc.ngay && dc.ngay.chua_kiem) || (dc.qua_han && dc.qua_han.chua_kiem)) baoTin(vdTomTatDongBo(kq));
    else toast(vdTomTatDongBo(kq), 4500);
    return true;
  } catch (e) { busy(false); baoTin((e && e.message) || 'Chưa kéo được đơn'); return false; }
}

async function scrVdCod() {
  frame('Đối soát COD', '<div class="emp"><div class="e1">⏳</div></div>');
  var conMan = vgbManNay(scrVdCod);
  var ng = vdNgay || today();
  var ds;
  try { ds = await api('vagabond.van_don.doi_soat_cod', { ngay: ng }); }
  catch (e) { if (conMan()) frame('Đối soát COD', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var html = '<div class="card" style="padding:12px 14px"><input type="date" class="hin" id="codDate" value="' + ng + '" style="margin:0"></div>';
  if (!ds.length) html += '<div class="emp"><div class="e1">💵</div><div>Chưa có đơn Đã giao nào trong ngày này.</div></div>';
  ds.forEach(function (g) {
    html += '<div class="sec">' + h(g.ten) + ' · ' + g.so_don + ' đơn đã giao</div><div class="card" style="padding:12px 14px;line-height:1.9">';
    g.don.forEach(function (d) {
      /* Bay ra vi sao mot don khong con COD: truoc day man nay chi hien con
         so, don khach da chuyen khoan van doi shipper nop tien ma khong noi
         ly do (Sales bao lai 13/08/2026). */
      var ghi = d.coc ? '<span style="color:#b45309">⚠️ khách cọc trước (' + h(d.pt) + '), xem lại phần thu khi giao</span>' : d.chua_ro
        ? '<span style="color:#b45309">⚠️ chưa chọn phương thức</span>'
        : (d.thu_tien_mat ? '<span style="color:#6b7280">' + h(d.pt) + '</span>'
                          : '<span style="color:#0e7490">' + h(d.pt) + ' · không thu</span>');
      html += '<div style="display:flex;justify-content:space-between;font-size:13px;gap:8px;align-items:flex-start">'
        + '<span style="flex:1;min-width:0">' + (d.ma_don ? '#' + h(d.ma_don) : h(d.name)) + ' · ' + h(d.khach || 'Khách lẻ')
        + (d.chuyen ? ' · 🧺' + h(d.chuyen) : '')
        + '<br>' + ghi
        + (d.lech ? '<br><span style="color:#0e7490;font-size:12px">vận đơn đang ghi ' + money(d.cod_tren_van_don) + ' đ, máy đã trừ ra</span>' : '')
        + '</span>'
        + '<span style="white-space:nowrap"><b>' + (d.cod ? money(d.cod) : '0') + '</b>' + (d.da_doi_soat ? ' ✅' : '') + '</span></div>';
    });
    html += '<div style="display:flex;justify-content:space-between;margin-top:6px;border-top:1px solid #e5e7eb;padding-top:6px"><b>Tổng COD phải nộp</b><b>' + money(g.tong_cod) + ' đ</b></div>';
    if (g.so_don_chua_ro > 0) html += '<div style="color:#b45309;font-size:12.5px;margin-top:3px">⚠️ ' + g.so_don_chua_ro + ' đơn chưa rõ cách thanh toán, con số trên có thể còn sai. Vào Doanh thu sửa hoá đơn rồi mở lại màn này.</div>';
    if (g.chua_doi_soat > 0) html += '<div style="display:flex;justify-content:space-between;color:#b3261e"><span>Chưa nộp về</span><b>' + money(g.chua_doi_soat) + ' đ</b></div>';
    else if (g.tong_cod > 0) html += '<div style="color:#15803d;font-size:13px">Đã đối soát đủ ✅</div>';
    /* Sales bam duoc tu 13/08/2026: cuoi ngay chinh cac ban Sales ngoi dem
       tien shipper nop ve. */
    if ((isSales() || vdLaKeToan()) && g.so_don_chua > 0 && g.shipper.indexOf('@') > -1)
      html += '<button class="btn" data-cod="' + h(g.shipper) + '" style="margin-top:8px">✔ Đã nhận đủ ' + money(g.chua_doi_soat) + ' đ từ ' + h(g.ten) + '</button>';
    html += '</div>';
  });
  var b = frame('Đối soát COD', html);
  var di = document.getElementById('codDate');
  if (di) di.onchange = function () { if (di.value) { vdNgay = di.value; go(scrVdCod, true); } };
  b.addEventListener('click', async function (e) {
    var el = e.target.closest('[data-cod]'); if (!el) return;
    if (!await xacNhan('Xác nhận ĐÃ NHẬN ĐỦ tiền COD shipper nộp về? Toàn bộ đơn Đã giao của bạn này trong ngày sẽ được đánh dấu đã đối soát.')) return;
    busy(true);
    try {
      var kq = await api('vagabond.van_don.xac_nhan_cod', { shipper: el.getAttribute('data-cod'), ngay: vdNgay || today() });
      busy(false);
      toast('Đã xác nhận ' + kq.so_don + ' đơn · ' + money(kq.tong) + ' đ', 3500);
    } catch (er) { busy(false); baoTin((er && er.message) || 'Lỗi'); }
    go(scrVdCod, true);
  });
}

function vdGioNgan(t) {
  var s = String(t || '');
  if (s.length < 16) return s;
  return s.slice(11, 16) + ' ngày ' + s.slice(8, 10) + '/' + s.slice(5, 7);
}
/* Man khach ky tay. May chu nhan data URL PNG cua the canvas roi luu thanh
   tep dinh kem (vagabond.van_don.luu_chu_ky). */
function scrVdKy(name, d) {
  var html = '<div class="card" style="padding:12px 14px;line-height:1.6">' +
    '<div><b>' + (d.ma_don ? '#' + h(d.ma_don) : h(name)) + '</b> · ' + h(d.khach || 'Khách lẻ') + '</div>' +
    (d.dia_chi ? '<div style="color:#6b7280;font-size:13px">' + h(d.dia_chi) + '</div>' : '') +
    (d.tien_thu_ho ? '<div><b>Thu hộ (COD): ' + money(d.tien_thu_ho) + ' đ</b></div>' : '') + '</div>';
  html += '<div class="card" style="padding:12px 14px">' +
    '<input class="tin" id="vdkTen" placeholder="Tên người ký" value="' + h(d.nguoi_nhan || d.khach || '') + '">' +
    '<div style="font-size:12px;color:#6b7280;margin:10px 0 6px">Mời khách ký vào khung dưới</div>' +
    '<canvas id="vdkCanvas" style="width:100%;height:200px;background:#fff;border:1.5px dashed #b9c7cc;border-radius:12px;touch-action:none;display:block"></canvas>' +
    '</div>';
  frame('Khách ký nhận', html, { footer: '<div style="display:flex;gap:8px"><button class="btn gh" id="vdkXoa" style="flex:1">Xoá nét</button><button class="btn" id="vdkLuu" style="flex:2">Lưu chữ ký</button></div>' });
  setTimeout(function () {
    var cv = document.getElementById('vdkCanvas');
    if (!cv) return;
    var ctx = cv.getContext('2d');
    var tl = window.devicePixelRatio || 1;
    var rong = cv.clientWidth || cv.offsetWidth || 300, cao = cv.clientHeight || 200;
    cv.width = Math.round(rong * tl); cv.height = Math.round(cao * tl);
    ctx.scale(tl, tl);
    function xoa() { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, rong, cao); }
    xoa();
    ctx.lineWidth = 2.2; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#111827';
    var dangVe = false, daVe = false;
    function toa(ev) { var q = cv.getBoundingClientRect(); return { x: ev.clientX - q.left, y: ev.clientY - q.top }; }
    cv.addEventListener('pointerdown', function (ev) {
      ev.preventDefault(); dangVe = true; daVe = true;
      var p = toa(ev); ctx.beginPath(); ctx.moveTo(p.x, p.y);
      try { cv.setPointerCapture(ev.pointerId); } catch (e0) { }
    });
    cv.addEventListener('pointermove', function (ev) {
      if (!dangVe) return; ev.preventDefault();
      var p = toa(ev); ctx.lineTo(p.x, p.y); ctx.stroke();
    });
    cv.addEventListener('pointerup', function () { dangVe = false; });
    cv.addEventListener('pointercancel', function () { dangVe = false; });
    cv.addEventListener('pointerleave', function () { dangVe = false; });
    var bx = document.getElementById('vdkXoa');
    if (bx) bx.onclick = function () { xoa(); daVe = false; };
    var bl = document.getElementById('vdkLuu');
    if (bl) bl.onclick = async function () {
      if (!daVe) return baoTin('Chưa có nét ký nào, vui lòng mời khách ký.');
      var ten = (document.getElementById('vdkTen') || {}).value || '';
      busy(true);
      try {
        await api('vagabond.van_don.luu_chu_ky', { name: name, anh: cv.toDataURL('image/png'), nguoi_ky: ten });
        busy(false); toast('Đã lưu chữ ký');
      } catch (er) { busy(false); return baoTin((er && er.message) || 'Lưu chữ ký lỗi'); }
      go(function () { return scrVdView(name); }, true);
    };
  }, 0);
}
function vdLaBookApp(d) {
  return ['Ahamove', 'GreenSM', 'Grab', 'BE', 'Lalamove'].indexOf(d.kenh) >= 0;
}
function vdCanAnhGiao(d) {
  return !d.diem_pickup && d.kenh !== 'Khách tự lấy' && !vdLaBookApp(d);
}
async function scrVdView(name) {
  vdBatViTri();
  frame('Chi tiết vận đơn', '<div class="emp"><div class="e1">⏳</div></div>');
  var conMan = vgbManNay(scrVdView);
  var d;
  try { d = await api('frappe.client.get', { doctype: 'Van Don', name: name }); if (!vtShipper) { try { vtShipper = await api('vagabond.van_don.ds_shipper'); } catch (e11) { vtShipper = []; } } await vdNapDiem(); }
  catch (e) { if (conMan()) frame('Chi tiết vận đơn', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  if (!conMan()) return;
  /* Đơn đổi sau khi phân công, hộp đã kiểm chưa: đọc hỏng thì màn vẫn mở như thường. */
  var cn = {};
  try { cn = await api('vagabond.van_don.dau_chong_nham', { name: name }) || {}; } catch (eN) { cn = {}; }
  if (!conMan()) return;
  if (d.trang_thai === 'Huỷ') cn = { lan_gan: cn.lan_gan }; /* vận đơn huỷ chỉ còn xem lại lịch sử phân công */
  d.diem_hen = cn.diem_hen || '';
  var hopO = { vd: 1, name: name, khach: d.khach, ma: d.ma_don || name, sdt: d.sdt, loi_chuc: d.ghi_chu_in, mon: cn.mon || (d.mon || []).map(function (m) { return { ten: m.ten || m.ma_hang, sl: m.so_luong }; }) };
  /* v617: thanh tiến độ 1-2-3-4 của vận đơn, ngay đầu màn (anh Việt 28/10/2026). */
  var vdB = buocVanDon(d);
  var html = vdKhoiTien(cn.tien, d.tien_thu_ho, isSales()) + vdKhoiXn(cn.xn, isSales()) + vdKhoiDoi(cn.doi, isSales()) + '<div class="card" data-vdbuoc="1" style="padding:12px 10px 10px">' + veBuoc(vdB.buoc, vdB.hienTai, 'Tiến độ vận đơn') + '</div>' +
    '<div class="card" style="padding:12px 14px;line-height:1.7">' +
    '<div style="display:flex;justify-content:space-between"><b>' + (d.ma_don ? '#' + h(d.ma_don) : h(d.name)) + '</b><span>' + h(d.trang_thai) + '</span></div>' +
    '<div>' + h(d.khach || 'Khách lẻ') + (d.sdt ? ' · <a href="tel:' + h(d.sdt) + '">' + h(d.sdt) + '</a>' : '') + '</div>' +
    (d.la_dieu_chuyen
      ? '<div style="margin-top:6px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:10px;padding:9px 11px;font-size:13px;line-height:1.6">' +
        '<div style="font-size:11.5px;color:#0f766e;font-weight:800;letter-spacing:.4px">ĐIỀU CHUYỂN NỘI BỘ' +
        (d.chung_tu_goc ? ' · ' + h(d.chung_tu_goc) : '') +
        (d.tt_chung_tu === 'Đã huỷ' ? ' <span style="color:#b91c1c">· PHIẾU GỐC ĐÃ HUỶ</span>' : '') + '</div>' +
        '<div style="margin-top:3px">📤 <b>Lấy tại ' + h(vdKhoNgan(d.kho_xuat)) + '</b></div>' +
        '<div style="color:#4b5563">' + h(d.dia_chi_lay || '') + '</div>' +
        '<div style="margin-top:4px">📥 <b>Giao tới ' + h(vdKhoNgan(d.kho_nhan)) + '</b></div>' +
        '<div style="color:#4b5563">' + h(d.dia_chi || '') + '</div>' +
        (d.bao_quan && d.bao_quan !== 'Thường'
          ? '<div style="margin-top:5px;color:#1d4ed8;font-weight:700">' +
            (d.bao_quan === 'Đông' ? '🧊 Hàng đông' : '❄️ Hàng mát') +
            (d.phut_ngoai_lanh ? ' · tối đa ' + d.phut_ngoai_lanh + ' phút ngoài lạnh' : '') + '</div>' : '') +
        (d.so_kien ? '<div style="margin-top:3px">📦 ' + d.so_kien + ' kiện</div>' : '') +
        (d.nguoi_giao ? '<div style="margin-top:3px">Người giao: <b>' + h(d.nguoi_giao) + '</b>' + (d.sdt_giao ? ' · <a href="tel:' + h(d.sdt_giao) + '">' + h(d.sdt_giao) + '</a>' : '') + '</div>' : '') +
        '</div>'
      : '<div style="font-size:13px">' + h(d.dia_chi || '(chưa có địa chỉ)') + '</div>') +
    '<div style="color:#6b7280;font-size:13px">' + h(d.kenh) + (d.gio_giao ? ' · khung ' + h(d.gio_giao) : '') + (d.shipper ? ' · ' + h(vdTen(d.shipper)) : '') + (d.chuyen ? ' · 🧺' + h(d.chuyen) : '') + '</div>' +
    vdChipXn(cn.xn) + ((d.mon && d.mon.length) ? '<div style="margin-top:8px;padding-top:8px;border-top:1px dashed #e5e7eb">' +
      '<div style="font-size:12px;color:#6b7280;letter-spacing:.4px">HÀNG TRONG ĐƠN</div>' +
      d.mon.map(function (m) {
        return '<div style="display:flex;gap:8px;align-items:flex-start;padding:4px 0">' +
          '<span style="flex:1;min-width:0"><b>' + h(m.ten || m.ma_hang || '') + '</b>' +
          (m.ma_hang ? '<span style="color:#a0a6b4;font-size:12px"> · ' + h(m.ma_hang) + '</span>' : '') +
          (m.tang ? '<span style="color:#b45309;font-size:12px"> · tặng</span>' : '') +
          (m.ghi_chu ? '<div style="color:#7a5b2e;font-size:12px;line-height:1.4">' + h(m.ghi_chu) + '</div>' : '') +
          '</span><b style="flex:none">&times;' + (m.so_luong || 0) + '</b></div>';
      }).join('') + '</div>' : '') +
    (d.tien_thu_ho ? '<div data-vdcod="1"><b>Thu hộ (COD): ' + money(d.tien_thu_ho) + ' đ</b>' + (d.da_doi_soat ? ' <span style="color:#15803d;font-size:13px">đã đối soát ✅</span>' : '') +
      (!d.la_dieu_chuyen && !d.da_doi_soat && d.trang_thai !== 'Đã giao' && d.trang_thai !== 'Huỷ' && vdLaShipper() && !((cn.tien || {}).tt === 'cho') ? '<div><button type="button" class="btn gh" data-va="kiemtien" style="width:auto;min-height:44px;margin:6px 0 4px;padding:0 16px">💰 Nhờ Sales kiểm lại tiền</button></div>' : '') + '</div>' : '') +
    (d.hoa_don ? '<div style="color:#6b7280;font-size:13px">Hoá đơn: ' + h(d.hoa_don) + '</div>' : '') +
    /* Don pickup: dia chi giao o tren la dia chi khach, khong phai noi
       khach den. Khong ghi ro cho nay thi nguoi truc quay doc nham. */
    (d.diem_pickup ? '<div style="margin-top:10px;padding:9px 11px;background:#f5f3ff;border:1.5px solid #ddd6fe;border-radius:10px">' +
      '<div style="font-size:11.5px;color:#6d28d9;font-weight:800;letter-spacing:.3px">KHÁCH TỰ RA LẤY</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:2px">' + h(vdNhanDiem(d.diem_pickup)) + '</div>' +
      (vdDiemDiaChi(d.diem_pickup) ? '<div style="color:#4b5563;font-size:13px">' + h(vdDiemDiaChi(d.diem_pickup)) + '</div>' : '') +
      (d.nguoi_trao ? '<div style="color:#15803d;font-size:13px;margin-top:3px">Đã trao tay bởi ' + h(vdTen(d.nguoi_trao)) + '</div>' : '') +
      ((d.shipper || d.booking_id) && d.trang_thai !== 'Đã giao'
        ? '<div style="color:#0369a1;font-size:13px;margin-top:3px">🚕 Đang được chở tới quầy này'
          + (d.shipper ? ' bởi ' + h(vdTen(d.shipper)) : '') + ', khách chưa nhận</div>' : '') +
      '</div>' : '') +
    /* Nút X ở góc ảnh giao và chữ ký (anh Việt 24/08/2026). Shipper chụp
       nhầm đơn khác thì trước đây tấm ảnh nằm lại vĩnh viễn, mà sales vẫn
       tải đúng tấm đó gửi khách.

       Hai mốc chặn khác nhau, vì hai thứ này khác nhau: ảnh giao chặn khi
       đã đối soát COD (tấm đó là căn cứ của một lần đối tiền thật); chữ ký
       chặt hơn, chỉ gỡ được khi đơn còn Chờ giao hoặc Đang giao, vì đó là
       bằng chứng khách đã nhận hàng. Máy chủ chặn lại lần nữa. */
    (d.anh_giao ? '<div style="margin-top:10px">' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:5px">Ảnh giao thành công' + (d.da_bao_pancake ? '' : '') + '</div>' +
      '<div style="display:flex;padding-top:6px">' +
      oTep({
        url: d.anh_giao, ten: 'Ảnh giao', anh: 1, co: 118,
        mo: 'data-vdxem="' + h(d.anh_giao) + '"',
        go: vdGoDuocAnh(d) ? 'data-vdgo="anh_giao"' : ''
      }) + '</div></div>' : '') +
    (d.anh_kiem_hop ? '<div style="margin-top:10px">' +
      '<div style="font-size:13px;color:#475467;margin-bottom:5px">Ảnh kiểm hộp' + (d.kiem_hop_luc ? ' · ' + h(vdGioNgan(d.kiem_hop_luc)) : '') + '</div>' +
      '<div style="display:flex;padding-top:6px">' + oTep({ url: d.anh_kiem_hop, ten: 'Ảnh kiểm hộp', anh: 1, co: 118, mo: 'data-vdxem="' + h(d.anh_kiem_hop) + '"',
        go: vdGoDuocAnh(d) ? 'data-vdgo="anh_kiem_hop"' : '' }) + '</div></div>' : '') +
    (d.chu_ky ? '<div style="margin-top:10px">' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:5px">✍️ Khách ký nhận' +
      (d.nguoi_ky ? ' · ' + h(d.nguoi_ky) : '') + (d.ky_luc ? ' · ' + h(vdGioNgan(d.ky_luc)) : '') + '</div>' +
      '<div style="position:relative;display:inline-block;padding-top:6px">' +
      '<a href="' + h(d.chu_ky) + '" target="_blank" rel="noopener" style="display:inline-block">' +
      '<img src="' + h(d.chu_ky) + '" alt="Chữ ký khách" style="width:230px;max-width:100%;background:#fff;border:1px solid #d7e6ea;border-radius:10px;display:block">' +
      '</a>' +
      (vdGoDuocKy(d)
        ? '<span class="xo" data-vdgo="chu_ky" title="Gỡ chữ ký này" ' +
          'style="position:absolute;top:-1px;right:-7px">✕</span>' : '') +
      '</div></div>'
      : (d.khong_ky ? '<div style="color:#b45309;font-size:13px;margin-top:8px">✍️ Khách không ký: ' + h(d.khong_ky) + '</div>' : '')) +
    (d.ly_do_loi ? '<div style="color:#b3261e;font-size:13px">Không giao được: ' + h(d.ly_do_loi) + '</div>' : '') +
    (Number(d.giao_lai) > 0 ? '<div style="color:#475467;font-size:13px">Giao lại lần ' + Number(d.giao_lai) + '</div>' : '') +
    (d.ghi_chu ? '<div style="color:#6b7280;font-size:13px;white-space:pre-wrap">' + h(d.ghi_chu) + '</div>' : '') + vdKhoiNhan(d) + '</div>' + vdKhoiCuoc(d, isSales() || vdLaKeToan());
  /* v1024: khách tự lấy trả tiền ngay tại quầy, khối tiền đứng trước mọi nút (76-don-giao-quay.js). */
  var coTien = (isSales() || hasRole('Accounts User') || hasRole('Accounts Manager')) && tdwVdCo(d);
  if (coTien) html += '<div class="card" id="vdTien" style="padding:12px 14px"></div>';
  if (cn.hen_lai) html += '<button class="btn" data-va="henlai" style="margin-top:4px">📅 Hẹn giao lại</button>';
  html += vdNutPhanCong(d);
  /* Pickup và book app hoàn thành không cần ảnh (anh Việt, issue237).
     Chi khac chu tren nut, vi nguoi truc quay khong "giao" ma "trao tan tay".
     Va khong co nut Book xe: khach dang tu ra lay. */
  var laPickup = !!d.diem_pickup;
  var dangGiao = d.trang_thai === 'Chờ giao' || d.trang_thai === 'Đang giao' || d.trang_thai === VD_TT_PICKUP;
  /* v930: nút việc chính đứng đầu các nút. Nhân viên giao hàng lấy bánh xong bấm
     Bắt đầu giao: máy ghi giờ rời tiệm và gửi khách link theo dõi. */
  /* v1097: kiểm hộp trước khi rời tiệm, đứng trên nút bắt đầu giao. Chỉ nhắc, không chặn. */
  if (dangGiao && !d.roi_bep_luc && cn.hop !== 1) {
    html += (cn.hop === 2 ? '<div style="font-size:14px;color:#93370d;font-weight:700;padding:8px 2px 0">Món hoặc lời chúc đổi sau khi kiểm hộp, mở hộp kiểm lại.</div>' : '') +
      '<button class="btn gh" data-va="kiemhop" style="margin-top:8px">📦 Kiểm hộp, chụp ảnh</button>';
  } else if (dangGiao && cn.hop === 1) html += '<div style="font-size:14px;color:#15803d;font-weight:700;padding:8px 2px 0">✅ Đã kiểm hộp</div>';
  if (vdChoBatDau(d)) {
    html += '<button class="btn" data-va="batdau" style="margin-top:4px">🛵 Đã lấy bánh, bắt đầu giao</button>' +
      '<div style="font-size:13px;color:#6b7280;padding:4px 2px 0">Khách nhận link theo dõi đơn ngay khi bấm.</div>';
  }
  if (d.roi_bep_luc) html += '<div style="font-size:13px;color:#0f766e;padding:6px 2px 0">🛵 Rời tiệm lúc ' + h(vdGioNgan(d.roi_bep_luc)) + '</div>';
  if (vdCoTheoDoi(d) && (isSales() || vdLaShipper())) {
    html += '<button class="btn gh" data-va="linktd" style="margin-top:8px">🔗 Chép link theo dõi gửi khách</button>';
  }
  if (dangGiao) {
    /* Ba chu khac nhau cho ba nguoi khac nhau dung mot nut. Ban shipper cho
       hop banh ra quay thi day KHONG phai luc khach nhan hang, nen chu phai
       noi dung viec cua ban ay, khong thi ban ay bam va don dong som. */
    var choToiQuay = laPickup && vdLaShipper() && !isSales() && !vdLaKeToan();
    html += '<button class="btn" data-va="giao" style="margin-top:4px">'
      + (choToiQuay ? '📦 Đã bỏ hàng xuống ' + h(vdDiemNgan(d.diem_pickup))
        : (laPickup || d.kenh === 'Khách tự lấy') ? '✓ Khách đã lấy' : vdCanAnhGiao(d) ? '📷 Đã giao, chụp ảnh' : '✓ Đã giao') + '</button>';
    var hang = [];
    if (vdLaShipper() && !d.shipper) hang.push('<button class="btn gh" data-va="nhan" style="flex:1">🙋 Nhận đơn</button>');
    /* Don pickup VAN book xe duoc, va do la truong hop thuong gap nhat:
       banh lam o 307 roi cho ra quay cho khach den lay. Xe cho toi DIEM,
       khong toi nha khach, va khong thu ho dong nao. */
    if (isSales() && !d.booking_id && !vdLaBookApp(d)) hang.push('<button class="btn gh" data-va="book" style="flex:1">'
      + (laPickup ? '🚕 Xe hãng chở ra ' + h(vdDiemNgan(d.diem_pickup)) : '🚕 Xe hãng') + '</button>');
    hang.push('<button class="btn gh" data-va="loi" style="flex:1;color:#b3261e">'
      + (laPickup ? '⚠️ Khách không ra lấy' : '⚠️ Không giao được') + '</button>');
    html += '<div style="display:flex;gap:8px;padding:8px 0 0">' + hang.join('') + '</div>';
  }
  /* Don dieu chuyen: nut sua nhung o may KHONG the tu biet.
     So kien la viec cua nguoi dong thung. Dieu kien bao quan thi may co
     doan theo tien to ma hang, nhung doan sai mot lo bo la mat tien that,
     nen luon phai sua duoc bang tay. */
  if (d.la_dieu_chuyen && d.trang_thai !== 'Huỷ' && d.trang_thai !== 'Đã giao') {
    html += '<button class="btn gh" data-va="suadc" style="margin-top:8px">📦 Sửa số kiện, bảo quản, người giao nhận</button>';
  }
  /* Chu ky la chung tu giao nhan: cho ky ca truoc va sau khi bam Da giao,
     chi giau di khi don da huy hoac da co chu ky. */
  if (!d.chu_ky && d.trang_thai !== 'Huỷ') {
    html += '<div style="display:flex;gap:8px;padding:8px 0 0">' +
      '<button class="btn gh" data-va="ky" style="flex:2">✍️ Khách ký nhận</button>' +
      (d.khong_ky ? '' : '<button class="btn gh" data-va="khongky" style="flex:1">Khách không ký</button>') +
      '</div>';
  }
  html += vdLanGan(cn.lan_gan);
  var b = frame('Chi tiết vận đơn', html);
  if (coTien) tdwVdNap(b.querySelector('#vdTien') || document.getElementById('vdTien'), d);
  b.addEventListener('click', async function (e) {
    var bao = e.target.closest('[data-dabao]');
    if (bao) return vdDaBao(name, bao.getAttribute('data-dabao'), function () { go(function () { return scrVdView(name); }, true); });
    var xnx = e.target.closest('[data-xnxong]');
    if (xnx) return vdXnXong(name, xnx.getAttribute('data-xnxong'), function () { go(function () { return scrVdView(name); }, true); });
    if (e.target.closest('[data-tiendung]')) {
      busy(true);
      try { await api('vagabond.van_don.da_kiem_tien', { name: name }); busy(false); toast('Đã báo lại người giao.'); } catch (eT) { busy(false); baoTin(errMsg(eT)); }
      return go(function () { return scrVdView(name); }, true);
    }
    var xem = e.target.closest('[data-vdxem]');
    if (xem && !e.target.closest('[data-vdgo]')) {
      window.open(xem.getAttribute('data-vdxem'), '_blank');
      return;
    }
    var cxx = e.target.closest('[data-cxxem]');
    if (cxx) return rndXemAnh(cxx.getAttribute('data-cxxem'));
    var go2 = e.target.closest('[data-vdgo]');
    if (go2) { e.stopPropagation(); return vdGoAnh(d, go2.getAttribute('data-vdgo')); }
    var el = e.target.closest('[data-va]'); if (!el) return;
    var k = el.getAttribute('data-va');
    if (k === 'chiduong') { vdMoDuong(vdDich(d)); return; }
    if (k === 'suadc') { return vdSuaDieuChuyen(d); }
    if (k === 'phancong') {
      await vdChonShipper(name, d, function () { go(function () { return scrVdView(name); }, true); });
      return;
    }
    if (k === 'ky') { return go(function () { return scrVdKy(name, d); }); }
    if (k === 'khongky') {
      var lk = await hoiNhap('Vì sao khách không ký? (gửi bảo vệ, giao qua cửa, khách bận tay...)', 'Khách không ký');
      if (!lk) return;
      busy(true);
      try { await api('vagabond.van_don.khach_khong_ky', { name: name, ly_do: lk }); busy(false); toast('Đã ghi nhận'); }
      catch (er) { busy(false); baoTin((er && er.message) || 'Lỗi'); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'henlai') return vdHenLai(name, d.ly_do_loi, function () { go(function () { return scrVdView(name); }, true); });
    if (k === 'kiemtien') {
      busy(true);
      try { var kT = await api('vagabond.van_don.nho_kiem_tien', { name: name }); busy(false); toast(kT.da_nho ? 'Đã báo trước đó, đang chờ Sales.' : 'Đã báo Sales. Chờ câu trả lời rồi hãy thu tiền.', 4000); } catch (eK) { busy(false); baoTin(errMsg(eK)); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'linktd') { return vdChepLinkTheoDoi(name); }
    if (k === 'kiemhop') return vdKiemHop(hopO, function () { go(function () { return scrVdView(name); }, true); });
    if (k === 'batdau') {
      if (cn.hop !== 1 && await new Promise(function (x) { vdKiemHop(hopO, x, 'Bỏ qua, đi giao luôn'); }) === 'da') toast('Đã kiểm hộp, bắt đầu giao.');
      busy(true);
      try { await api('vagabond.theo_doi_giao.bat_dau_giao', { name: name }); busy(false); toast('Đã ghi giờ rời tiệm, khách nhận link theo dõi.', 3000); vdSauBatDau(); }
      catch (er0) { busy(false); baoTin((er0 && er0.message) || 'Lỗi'); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'nhan') {
      busy(true);
      try { var kqN = await vdGoiThay('vagabond.van_don.nhan_don', { name: name }, vdThay(d)); busy(false); if (kqN) toast('Đã nhận đơn'); }
      catch (er) { busy(false); baoTin((er && er.message) || 'Lỗi'); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'phi_book') {
      var phi = await hoiNhap('Chi phí book app thực tế (đồng)', String(d.phi_giao || 0));
      if (phi === null || phi === undefined) return;
      if (!String(phi).trim() || !Number.isFinite(Number(phi)) || Number(phi) < 0 || !Number.isInteger(Number(phi))) {
        baoTin('Nhập số đồng không âm, không có dấu phân cách.'); return;
      }
      busy(true);
      try { await api('vagabond.van_don.luu_phi_book', { name: name, phi: Number(phi) }); toast('Đã lưu phí book app'); }
      catch (er) { baoTin((er && er.message) || 'Chưa lưu được phí'); }
      finally { busy(false); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'giao') {
      var hoanTat = async function (blob) {
        busy(true);
        try {
          var fu = blob ? await vdUpload(blob, 'Van Don', name, 'anh_giao') : null;
          var kq = await api('vagabond.van_don.giao_xong', { name: name, file_url: fu });
          toast(kq.toi_quay
            ? 'Đã ghi nhận bỏ hàng xuống ' + vdDiemNgan(kq.diem_pickup) + '. Đơn về lại hàng chờ khách lấy.'
            : kq.da_bao_pancake ? 'Đã giao ✅' : 'Đã giao, nhưng đơn trong sổ đơn chưa đổi trạng thái. Sales kiểm lại đơn.', 4000);
        } catch (er) { baoTin((er && er.message) || 'Chưa lưu được kết quả giao'); }
        finally { busy(false); }
        go(function () { return scrVdView(name); }, true);
      };
      if (vdCanAnhGiao(d)) return vdChupAnh(hoanTat);
      /* Khách tự ra lấy: đối chiếu trước khi trao, đường này trước đây ghi thẳng không hỏi. */
      if ((laPickup || d.kenh === 'Khách tự lấy') && !(vdLaShipper() && !isSales() && !vdLaKeToan()) && !await vdHoiTrao(hopO)) return;
      return hoanTat(null);
    }
    if (k === 'loi') {
      var ld = await hoiNhap('Vì sao không giao được? (khách không nghe máy, sai địa chỉ...)', '');
      if (!ld) return;
      busy(true);
      try { await api('vagabond.van_don.giao_loi', { name: name, ly_do: ld }); busy(false); }
      catch (er) { busy(false); baoTin((er && er.message) || 'Lỗi'); }
      return go(function () { return scrVdView(name); }, true);
    }
    if (k === 'book') return vdChonXe(name);
    if (k === 'cuoc') return go(function () { return scrVdCuoc(name, d.kenh); });
    if (k === 'goixe') return vdMoXe(name, d.kenh);
  });
}

var vdTay = null;
function vdTayDoc() {
  if (!vdTay) return;
  var g = function (id) { var el = document.getElementById(id); return el ? el.value : ''; };
  vdTay.ma = g('vdtMa'); vdTay.khach = g('vdtKhach'); vdTay.sdt = g('vdtSdt');
  vdTay.diachi = g('vdtDiaChi'); vdTay.cod = g('vdtCod');
  vdTay.ngay = g('vdtNgay') || vdTay.ngay;
}
var VD_KHUNG_GIO = ['7h - 9h', '8h - 10h', '9h - 11h', '10h - 12h', '11h - 13h', '12h - 14h', '13h - 15h', '14h - 16h', '15h - 17h', '16h - 18h', '17h - 19h', '18h - 20h', '19h - 21h'];
var VD_PHU_NGOAI = 'Đặt trên app của hãng, chụp màn hình để ghi cuốc';
var VD_KENH_TAO = [
  { ten: 'Shipper nội bộ', icon: '🛵', mo: 'Shipper của tiệm, có xếp tuyến và đối soát COD' },
  { ten: 'Ahamove', mo: 'Xem cước rồi gọi xe ngay từ đây' },
  { ten: 'GreenSM', mo: VD_PHU_NGOAI },
  { ten: 'BE', mo: VD_PHU_NGOAI },
  { ten: 'Grab', mo: VD_PHU_NGOAI },
  { ten: 'Lalamove', mo: VD_PHU_NGOAI },
  { ten: 'Khách tự lấy', icon: '🏬', mo: 'Khách ra tiệm nhận, không cần shipper' }
];
/* Tạo vận đơn tay cho ngày đang xem. Phiếu chưa gõ gì thì đổi theo ngày mới, đang soạn dở thì giữ nguyên. */
function vdMoTaoTay(ngay) {
  vdNgay = ngay;
  if (vdTay && !vdTay.si && !vdTay.ma && !vdTay.khach && !vdTay.sdt && !vdTay.diachi && !vdTay.cod && !vdTay.gio) vdTay.ngay = ngay;
  return go(scrVdTao);
}
async function scrVdTao() {
  if (!isSales()) return baoTin('Chỉ sales tạo được vận đơn.');
  if (!vdTay) vdTay = { si: '', ma: '', khach: '', sdt: '', diachi: '', ngay: vdNgay || today(), gio: '', kenh: 'Shipper nội bộ', cod: '' };
  var html = '<div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    '<div class="hub" data-t="si" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Lấy từ hoá đơn (tự điền khách và địa chỉ)</div><div class="h1">' + h(vdTay.si || 'Chọn hoá đơn hoặc bỏ qua...') + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
    '<input class="tin" id="vdtMa" placeholder="Số đơn (91xxx / GF-xxx)" value="' + h(vdTay.ma) + '">' +
    '<input class="tin" id="vdtKhach" placeholder="Tên khách" value="' + h(vdTay.khach) + '">' +
    '<input class="tin" id="vdtSdt" placeholder="SĐT khách" inputmode="tel" value="' + h(vdTay.sdt) + '">' +
    '<textarea class="tin" id="vdtDiaChi" rows="2" placeholder="Địa chỉ giao - gõ vài chữ rồi bấm gợi ý">' + h(vdTay.diachi) + '</textarea>' +
    '<div id="vdtGoiY" style="display:none;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden"></div>' +
    '<div id="vdtToaDo" style="font-size:12px;color:' + (vdTay.lat ? '#15803d' : '#a0a6b4') + '">' + (vdTay.lat ? '📍 Đã có toạ độ chính xác, xếp tuyến khỏi đoán' : 'Gõ địa chỉ rồi chọn gợi ý để lưu kèm toạ độ') + '</div>' +
    '<input class="tin" id="vdtCod" placeholder="Tiền thu hộ COD (đ), 0 nếu đã thanh toán" data-oso="tien" inputmode="numeric" value="' + h(vdTay.cod) + '">' +
    '</div>';
  html += '<div class="sec">Giao khi nào, kênh nào</div><div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px"><span style="width:80px">Ngày giao</span><input type="date" class="hin" id="vdtNgay" value="' + h(vdTay.ngay) + '" style="flex:1;margin:0"></div>' +
    '<div class="hub" data-t="gio" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Khung giờ giao</div><div class="h1">' + h(vdTay.gio || 'Chọn khung giờ...') + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
    '<div class="hub" data-t="kenh" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Kênh giao</div><div class="h1">' + h(vdTay.kenh) + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
    '</div>';
  var b = frame('Tạo vận đơn', html, { footer: '<button class="btn" id="vdtLuu">Lưu vận đơn</button>' });
  b.addEventListener('click', async function (e) {
    if (e.target.closest('[data-t="si"]')) {
      vdTayDoc(); busy(true);
      var si;
      try { si = await getList('Sales Invoice', { fields: ['name', 'customer_name', 'grand_total', 'remarks', 'custom_pancake_display_id'], filters: { posting_date: ['>=', vdTay.ngay || today()], docstatus: ['<', 2], vgb_huy: 0 }, limit_page_length: 100, order_by: 'creation desc' }); }
      catch (er) { busy(false); return baoTin('Không tải được hoá đơn'); }
      busy(false);
      return sheet('Chọn hoá đơn', si.map(function (x) {
        var kh = khachTrenDon(x);
        return { value: x.name, label: '#' + (x.custom_pancake_display_id || '?') + ' · ' + (kh.ten || '') + ' · ' + money(x.grand_total) + ' đ', icon: '🧾' };
      }), vdTay.si, function (o) { vdTay.si = o.value; go(scrVdTao, true); }, true);
    }
    if (e.target.closest('[data-t="gio"]')) {
      vdTayDoc();
      var dsGio = [{ value: '', label: 'Không đặt khung giờ', icon: '🕓' }].concat(VD_KHUNG_GIO.map(function (t) { return { value: t, label: t, icon: '🕐' }; }));
      return sheet('Khung giờ giao', dsGio, vdTay.gio || '', function (o) { vdTay.gio = o.value; go(scrVdTao, true); });
    }
    if (e.target.closest('[data-t="kenh"]')) {
      vdTayDoc();
      return sheet('Kênh giao', VD_KENH_TAO.map(function (t) {
        var a = vdApp(t.ten); var it = { value: t.ten, label: t.ten, phu: t.mo };
        if (a) it.img = vdLogoApp(a); else it.icon = t.icon;
        return it;
      }), vdTay.kenh, function (o) { vdTay.kenh = o.value; go(scrVdTao, true); });
    }
  });
  var vdtTimer = null;
  var vdtOto = document.getElementById('vdtDiaChi');
  var vdtBox = document.getElementById('vdtGoiY');
  function vdtVeGoiY(ds) {
    if (!ds || !ds.length) { vdtBox.style.display = 'none'; vdtBox.innerHTML = ''; return; }
    vdtBox.innerHTML = ds.map(function (s, i) {
      return '<div data-gy="' + i + '" style="padding:10px 12px;border-bottom:1px solid #f1f2f4;cursor:pointer;font-size:14px">📍 ' + h(s.mo_ta) + '</div>';
    }).join('');
    vdtBox.style.display = 'block';
    vdtBox.onclick = async function (ev) {
      var el = ev.target.closest('[data-gy]');
      if (!el) return;
      var s = ds[parseInt(el.getAttribute('data-gy'), 10)];
      vdtBox.style.display = 'none';
      var td = document.getElementById('vdtToaDo');
      try {
        var ct = await api('vagabond.dia_chi.chi_tiet_dia_chi', { place_id: s.place_id });
        vdtOto.value = ct.dia_chi || s.mo_ta;
        vdTay.diachi = vdtOto.value; vdTay.lat = ct.lat || null; vdTay.lng = ct.lng || null;
        if (td) { td.innerHTML = vdTay.lat ? '📍 Đã có toạ độ chính xác, xếp tuyến khỏi đoán' : 'Chưa lấy được toạ độ, vẫn lưu được địa chỉ'; td.style.color = vdTay.lat ? '#15803d' : '#b45309'; }
      } catch (e) {
        vdtOto.value = s.mo_ta; vdTay.diachi = s.mo_ta;
        if (td) { td.innerHTML = 'Chưa lấy được toạ độ, vẫn lưu được địa chỉ'; td.style.color = '#b45309'; }
      }
    };
  }
  if (vdtOto) vdtOto.addEventListener('input', function () {
    vdTay.lat = null; vdTay.lng = null;
    if (vdtTimer) clearTimeout(vdtTimer);
    var q = (vdtOto.value || '').trim();
    if (q.length < 4) { vdtVeGoiY([]); return; }
    vdtTimer = setTimeout(async function () {
      try { var kq = await api('vagabond.dia_chi.goi_y_dia_chi', { q: q }); vdtVeGoiY((kq && kq.suggestions) || []); }
      catch (e) { vdtVeGoiY([]); }
    }, 450);
  });
  document.getElementById('vdtLuu').onclick = async function () {
    vdTayDoc();
    if (!vdTay.si && !vdTay.diachi.trim() && vdTay.kenh !== 'Khách tự lấy') return baoTin('Chọn hoá đơn hoặc nhập địa chỉ giao đã nhé.');
    busy(true);
    try {
      var nm = await api('vagabond.van_don.tao_van_don', {
        si_name: vdTay.si || '', ma_don: vdTay.ma, khach: vdTay.khach, sdt: vdTay.sdt, dia_chi: vdTay.diachi,
        ngay_giao: vdTay.ngay, gio_giao: vdTay.gio, tag_gio: vdTay.gio, lat: vdTay.lat || 0, lng: vdTay.lng || 0, kenh: vdTay.kenh, tien_thu_ho: parseFloat(vdTay.cod || 0) || 0
      });
      busy(false); toast('Đã tạo vận đơn'); vdTay = null;
      go(function () { return scrVdView(nm); }, true);
    } catch (er) { busy(false); baoTin((er && er.message) || 'Lưu lỗi'); }
  };
}

var cpTay = null;
function cpTayDoc() {
  if (!cpTay) return;
  var g = function (id) { var el = document.getElementById(id); return el ? el.value : ''; };
  [['tien', 'cptTien'], ['shd', 'cptShd'], ['noi', 'cptNoi'], ['ghichu', 'cptGhiChu'], ['lit', 'cptLit'], ['km', 'cptKm'], ['ngay', 'cptNgay']].forEach(function (c) {
    if (document.getElementById(c[1])) cpTay[c[0]] = g(c[1]);
  });
}
/* v1344 (anh Việt 01/01/2027): chụp hoá đơn, chụp đồng hồ là app tự điền. Ảnh tải lên RIÊNG TƯ, chưa gắn phiếu;
   máy chủ gắn vào đúng khoản khai lúc gửi (so_xe.nhan_anh). */
function cpMoi() { return { loai: 'Đổ xăng', tien: '', shd: '', noi: '', ghichu: '', lit: '', km: '', ngay: today(), hm: [], anh: '', anh_km: '' }; }
function cpO(id, nhan, gt, them, goiY) {
  return '<label style="flex:1;min-width:0;display:block"><span style="display:block;font-size:13px;color:#4b5563;font-weight:700;margin:0 0 5px">' + h(nhan) + '</span>' +
    '<input class="nt" id="' + id + '" ' + them + ' placeholder="' + h(goiY) + '" value="' + h(gt || '') + '" style="height:46px;width:100%"></label>';
}
function cpChupDoc(kieu, xong) {
  vdChupAnh(async function (blob) {
    var u = '', kq = null, loi = '';
    try { u = await vdTaiAnh(blob, 'xe-' + (kieu || 'giay-to').replace('_', '-'), {}); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không tải được ảnh, chụp lại.'); }
    busy(false); xong(u, null, 'dang_doc');
    if (!kieu) return;
    try { kq = await api('vagabond.so_xe.doc_anh', { anh: u, kieu: kieu }); } catch (e2) { loi = errMsg(e2); }
    xong(u, kq || {}, loi);
  });
}
/* Điền ô đang trống từ kết quả đọc ảnh, không đè ô người đã gõ. THUẦN trên f. Trả tên các ô đã điền. */
function cpDien(f, kq) {
  var ra = [];
  [['so_tien', 'tien', 'số tiền'], ['so_lit', 'lit', 'số lít'], ['so_hoa_don', 'shd', 'số hoá đơn'], ['nha_cung_cap', 'noi', 'nơi chi'], ['so_km', 'km', 'số km']].forEach(function (c) {
    if (kq[c[0]] == null || kq[c[0]] === '' || String(f[c[1]] || '').trim()) return;
    f[c[1]] = String(kq[c[0]]); ra.push(c[2]);
  });
  if (kq.ngay && kq.ngay !== f.ngay && (!f.ngay || f.ngay === today())) { f.ngay = kq.ngay; ra.push('ngày'); }
  if (kq.hang_muc && kq.hang_muc.length && !(f.hm || []).length) {
    f.hm = kq.hang_muc.slice(); ra.push('hạng mục');
    if (f.loai === 'Đổ xăng' && !kq.so_lit) f.loai = 'Bảo trì xe';
  }
  return ra;
}
function cpMoViec(x) {
  if (x.muc === 'duyet') { cpTT = 'Chờ duyệt'; cpLoai = ''; cpKhoang = 90; cpTu = null; cpDen = null; }
  return go(scrVdChiPhi);
}
/* Khối xe mình đang giữ: mục tới hạn đứng đầu, bấm vào mở sổ của xe. */
function cpKhoiXe(ds) {
  return ds.map(function (x) {
    var muc = (x.muc || []).map(function (m) {
      return '<div style="display:flex;gap:8px;align-items:center;padding:7px 0;border-top:1px solid #f1f5f9"><div style="flex:1;min-width:0;font-size:14px">' + h(m.cau) + '</div>' +
        tbiChipChu(m.tt === 'qua' ? 'r' : 'w', m.tt === 'qua' ? 'Trễ hạn' : 'Sắp tới hạn') + '</div>';
    }).join('');
    return '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:10px;align-items:center;min-height:44px"><div style="font-size:24px">🛵</div>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten) + '</div><div style="font-size:13px;color:#4b5563">Xe bạn đang giữ' +
      (x.km != null ? ' · ' + money(x.km) + ' km' : '') + '</div></div><button class="btn gh" data-cpxe="' + h(x.ma) + '" style="width:auto;margin:0;min-height:44px;padding:0 14px;font-size:14px">Sổ xe</button></div>' +
      (muc || '<div style="font-size:13.5px;color:#05603a;margin-top:4px">Nhớt, kiểm tra, giấy tờ đều còn hạn.</div>') + '</div>';
  }).join('');
}
/* ---------- Chi phi xang xe - sua xe (anh Viet + chi Dung 13/08/2026) -------
   Truoc day man nay nam lap trong chan man Van don, chi co mot danh sach
   tho khong loc duoc gi. Chi Dung theo doi chi phi xe hang thang nen xin
   chip loc, chip trang thai va nut xuat Excel.

   Nay tach han ra mot cua rieng duoi nut Van don. */
var cpGiu = null, cpTu = null, cpDen = null, cpKhoang = 30, cpTT = '', cpLoai = '';

function cpKhoangNgay() {
  if (cpTu && cpDen) return { tu_ngay: cpTu, den_ngay: cpDen };
  var d = new Date(); d.setDate(d.getDate() - (cpKhoang - 1));
  var t = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  return { tu_ngay: t, den_ngay: today() };
}

async function scrVdChiPhi() {
  if (!cpTay) cpTay = cpMoi();
  /* Chỉ đổi ô trên form thì vẽ lại từ số liệu vừa đọc, không gọi máy chủ. */
  var kq = cpGiu; cpGiu = null;
  if (!kq) frame('Chi phí xăng xe - sửa xe', '<div class="emp"><div class="e1">⏳</div><div>Đang tải chi phí...</div></div>');
  var conMan = vgbManNay(scrVdChiPhi);
  if (!kq) try { kq = await api('vagabond.van_don.chi_phi_danh_sach', cpKhoangNgay()); }
  catch (e) { if (!conMan()) return; frame('Chi phí xăng xe - sửa xe', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var ds = kq.rows || [];
  var laKt = !!kq.la_ke_toan;
  var dsXe = kq.xe || [], xeToi = dsXe.filter(function (x) { return x.cua_toi; });
  if (cpTay.xe == null) cpTay.xe = xeToi.length ? xeToi[0].ma : '';
  if (cpTay.xe && !dsXe.some(function (x) { return x.ma === cpTay.xe; })) cpTay.xe = '';

  var hNgay = kmHangChip(
    [[7, '7 ngày'], [30, '30 ngày'], [90, '90 ngày'], [365, '1 năm']].map(function (x) {
      return posChipNut('data-cpng="' + x[0] + '"', x[1], !cpTu && cpKhoang === x[0]);
    }).join('')) + '<div class="lcg-tu" style="display:flex;flex-direction:row;align-items:center;gap:8px;margin-top:9px">' +
    '<input type="date" class="hin" id="cpTu" value="' + h(cpKhoangNgay().tu_ngay) + '" style="flex:1;margin:0;min-width:0">' +
    '<span style="color:#9aa1ad">đến</span>' +
    '<input type="date" class="hin" id="cpDen" value="' + h(cpKhoangNgay().den_ngay) + '" max="' + today() + '" style="flex:1;margin:0;min-width:0">' +
    '</div>';
  var html = cpKhoiXe(xeToi);

  var hKhai = '';
  if (vdLaShipper() || laKt || xeToi.length) {
    var xeChon = dsXe.filter(function (x) { return x.ma === cpTay.xe; })[0], laSua = (kq.loai_sua || []).indexOf(cpTay.loai) >= 0;
    hKhai = '<div class="sec">Khai chi phí mới</div>' +
      '<div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
      '<div style="display:flex;gap:10px">' + tbiOAnh('cptAnh', cpTay.anh, 'Hoá đơn', 'app tự điền tiền, lít') +
      (xeChon ? tbiOAnh('cptAnhKm', cpTay.anh_km, 'Đồng hồ km', 'app tự điền số km') : '') + '</div>' +
      (cpTay.dang_doc ? '<div style="font-size:13.5px;color:#475467">Đang đọc ảnh, bạn vẫn gõ được.</div>'
        : cpTay.cau_doc ? '<div style="font-size:13.5px;line-height:1.45;color:' + (cpTay.doc_loi ? '#a1201a' : '#05603a') + '">' + h(cpTay.cau_doc) + '</div>' : '') +
      '<div class="hub" data-t="loai" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Loại chi phí</div><div class="h1">' + h(cpTay.loai) + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
      (dsXe.length ? '<div class="hub" data-t="xe" style="padding:10px 0;border:none;border-top:1px solid #f1f5f9"><div class="ht"><div class="h2">Xe</div><div class="h1">' +
        h(xeChon ? xeChon.ten : 'Xe riêng, không theo dõi') + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' : '') +
      (laSua ? '<div><div style="font-size:13px;color:#4b5563;margin-bottom:6px">Đã làm gì (chọn được nhiều, để máy nhắc lần sau)</div><div style="display:flex;flex-wrap:wrap;gap:7px">' +
        (kq.hang_muc || []).map(function (x) { return posChipNut('data-cphm="' + h(x) + '"', h(x), (cpTay.hm || []).indexOf(x) >= 0, false, '#0f766e'); }).join('') + '</div></div>' : '') +
      '<div style="display:flex;gap:10px">' + cpO('cptTien', 'Số tiền (đ)', cpTay.tien, 'data-oso="tien" inputmode="numeric"', 'Ví dụ: 100.000') +
      (cpTay.loai === 'Đổ xăng' ? cpO('cptLit', 'Số lít', cpTay.lit, 'data-oso="1" inputmode="decimal"', 'trên hoá đơn') : '') + '</div>' +
      '<div style="display:flex;gap:10px">' + (xeChon ? cpO('cptKm', 'Số km đồng hồ', cpTay.km, 'data-oso="tien" inputmode="numeric"', xeChon.km != null ? 'lần trước ' + money(xeChon.km) : 'Ví dụ: 12.500') : '') +
      cpO('cptNgay', 'Ngày chi', cpTay.ngay || today(), 'type="date" max="' + today() + '"', '') + '</div>' +
      cpO('cptNoi', 'Nơi chi', cpTay.noi, '', 'Ví dụ: Petrolimex CHXD 25') +
      '<div style="display:flex;gap:10px">' + cpO('cptShd', 'Số hoá đơn', cpTay.shd, '', 'nếu có') + cpO('cptGhiChu', 'Ghi chú', cpTay.ghichu, '', 'nếu có') + '</div>' +
      '<button class="btn" id="cptLuu">' + (cpTay.anh ? 'Gửi duyệt' : '📷 Chụp hoá đơn') + '</button>' +
      '</div>';
  }
  /* Người khai mở màn là để khai: form đứng trước bộ lọc. Người duyệt thì danh sách cần trước. */
  if (!laKt) html += hKhai;

  /* Chip TRANG THAI va chip LOAI CHI: hai hang rieng, giao nhau duoc, moi
     chip deo so khoan cua nhom do. */
  var TT = [{ k: '', nhan: '📚 Tất cả', loc: function () { return true; } }];
  var TTICON = { 'Chờ duyệt': '⏳', 'Đã duyệt': '👍', 'Từ chối': '⛔', 'Đã hoàn ứng': '✅' };
  (kq.trang_thai_co || []).forEach(function (t) {
    TT.push({ k: t, nhan: (TTICON[t] || '•') + ' ' + h(t), loc: function (r) { return (r.trang_thai || '') === t; } });
  });
  var LO = [{ k: '', nhan: 'Mọi loại chi', loc: function () { return true; } }];
  (kq.loai_co || []).forEach(function (t) {
    LO.push({ k: t, nhan: h(t), loc: function (r) { return (r.loai || '') === t; } });
  });
  if (!locTim(TT, cpTT) || locTim(TT, cpTT).k !== cpTT) cpTT = '';
  if (!locTim(LO, cpLoai) || locTim(LO, cpLoai).k !== cpLoai) cpLoai = '';
  var fT = locTim(TT, cpTT), fL = locTim(LO, cpLoai);
  html += locGonThe([{ ten: 'Trạng thái', tap: cpTT, html: locHang(TT, cpTT, 'data-cptt', ds) }, { ten: 'Loại chi', tap: cpLoai, html: locHang(LO, cpLoai, 'data-cplo', ds.filter(fT.loc)) },
    { ten: 'Khoảng ngày', ngay: 1, mac: 1, chu: locGonKhoang(cpKhoangNgay().tu_ngay, cpKhoangNgay().den_ngay), html: hNgay }]);

  var loc = ds.filter(function (r) { return fT.loc(r) && fL.loc(r); });
  var tong = loc.reduce(function (a, r) { return a + Number(r.so_tien || 0); }, 0);
  var nhanLoc = [cpTT ? fT.nhan : '', cpLoai ? fL.nhan : ''].filter(Boolean).join(' · ');
  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800;letter-spacing:.3px">TỔNG THEO BỘ LỌC' +
    (nhanLoc ? ' · ' + h(nhanLoc) : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + loc.length + ' khoản chi</span>' +
    '<b style="font-size:20px;color:#0f766e">' + money(tong) + ' đ</b></div></div>';

  if (laKt || isSales()) {
    html += '<button class="btn gh" id="cpXuat" style="margin:0 0 10px">📊 Xuất Excel ' + loc.length + ' khoản</button>';
  }
  if (laKt) html += hKhai;

  html += '<div class="sec">' + (laKt ? 'Tất cả chi phí · bấm vào để duyệt' : 'Chi phí của tôi') + '</div><div class="card">';
  if (!ds.length) html += '<div class="emp" style="padding:20px"><div class="e1">⛽</div><div>Chưa có khoản nào trong khoảng này.</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:20px"><div class="e1">✅</div><div>Không có khoản nào thuộc nhóm <b>' + h(nhanLoc) + '</b>.</div></div>';
  loc.forEach(function (r) {
    var vn = String(r.ngay || '').split('-').reverse().join('/');
    html += '<div class="hub" data-cp="' + h(r.name) + '"><div class="hi">' + (TTICON[r.trang_thai] || '⏳') + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.loai) + ' · ' + money(r.so_tien) + ' đ</div>' +
      '<div class="h2">' + vn + ' · ' + h(r.ten_nguoi || (r.shipper || '').split('@')[0]) + ' · ' + h(r.trang_thai) + (r.so_hoa_don ? ' · HĐ ' + h(r.so_hoa_don) : '') + '</div>' +
      (r.nha_cung_cap ? '<div class="h2">' + h(r.nha_cung_cap) + '</div>' : '') +
      (r.ten_xe ? '<div class="h2">' + h([r.ten_xe, r.so_km != null && r.so_km !== '' ? money(r.so_km) + ' km' : '', r.so_lit ? String(r.so_lit).replace('.', ',') + ' lít' : '', r.hang_muc].filter(Boolean).join(' · ')) + '</div>' : '') +
      (r.canh_bao || []).map(function (c) { return '<div class="h2" style="color:#7a3306;font-size:13px;line-height:1.4">⚠️ ' + h(c) + '</div>'; }).join('') +
      (r.ghi_chu_duyet ? '<div class="h2" style="color:#b3261e">' + h(r.ghi_chu_duyet) + '</div>' : '') + '</div>' +
      '<div style="flex:none">' + (r.anh_hoa_don ? '<a href="' + h(r.anh_hoa_don) + '" target="_blank" aria-label="Xem ảnh hoá đơn" style="flex:none;min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:20px">📷</a>' : '') +
      (r.anh_km ? '<a href="' + h(r.anh_km) + '" target="_blank" aria-label="Xem ảnh đồng hồ km" style="flex:none;min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:20px">🧭</a>' : '') + '</div></div>';
  });
  html += '</div>';

  if (!conMan()) return;
  var b = frame('Chi phí xăng xe - sửa xe', html, {});
  Array.prototype.forEach.call(document.querySelectorAll('[data-cpng]'), function (el) {
    el.onclick = function () { cpKhoang = +el.getAttribute('data-cpng'); cpTu = null; cpDen = null; go(scrVdChiPhi, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-cptt]'), function (el) {
    el.onclick = function () { cpTT = el.getAttribute('data-cptt'); go(scrVdChiPhi, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-cplo]'), function (el) {
    el.onclick = function () { cpLoai = el.getAttribute('data-cplo'); go(scrVdChiPhi, true); };
  });
  var it = document.getElementById('cpTu'), id2 = document.getElementById('cpDen');
  var doiNgay = function () {
    if (!it.value || !id2.value) return;
    if (it.value > id2.value) return toast('Ngày bắt đầu phải trước ngày kết thúc.');
    cpTu = it.value; cpDen = id2.value; go(scrVdChiPhi, true);
  };
  if (it) it.onchange = doiNgay;
  if (id2) id2.onchange = doiNgay;

  var bx = document.getElementById('cpXuat');
  if (bx) bx.onclick = async function () {
    busy(true);
    try {
      var ts = cpKhoangNgay();
      if (cpTT) ts.trang_thai = cpTT;
      if (cpLoai) ts.loai = cpLoai;
      var f = await api('vagabond.van_don.chi_phi_xuat_excel', ts);
      busy(false);
      bcTaiVe(f.ten_file, f.b64);
      toast('Đã tải ' + f.ten_file);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Xuất Excel lỗi'); }
  };

  var chup = function (kieu, truong) {
    cpTayDoc(); var f = cpTay;
    cpChupDoc(kieu, function (u, k, loi) {
      if (cpTay !== f) return;
      if (conMo()) cpTayDoc();
      f[truong] = u; f.dang_doc = loi === 'dang_doc' ? 1 : 0;
      if (k) {
        var o = cpDien(f, k);
        f.doc_loi = o.length ? 0 : 1;
        f.cau_doc = o.length ? 'App đã điền ' + o.join(', ') + '. Xem lại, sai thì sửa.' : (loi ? 'Không đọc được ảnh, gõ tay các ô. (' + loi + ')' : 'App không đọc thêm được ô nào trên ảnh này, gõ tay phần còn trống.');
      }
      ve();
    });
  };
  var conMo = function () { return S.stack[S.stack.length - 1] === scrVdChiPhi; };
  var ve = function () { if (!conMo()) return; cpGiu = kq; scrVdChiPhi(); };
  b.addEventListener('click', function (e) {
    if (e.target.closest('#cptAnh')) return chup('hoa_don', 'anh');
    if (e.target.closest('#cptAnhKm')) return chup('dong_ho', 'anh_km');
    var hm = e.target.closest('[data-cphm]');
    if (hm) {
      cpTayDoc(); var x = hm.getAttribute('data-cphm'), co = (cpTay.hm || []).slice(), vt = co.indexOf(x);
      if (vt >= 0) co.splice(vt, 1); else co.push(x);
      cpTay.hm = co; return ve();
    }
    var sx = e.target.closest('[data-cpxe]');
    if (sx) return tbiMo(sx.getAttribute('data-cpxe'));
    if (e.target.closest('[data-t="xe"]')) {
      cpTayDoc();
      return sheet('Chi cho xe nào?', dsXe.map(function (x) { return { value: x.ma, label: x.ten, phu: x.cua_toi ? 'Xe bạn đang giữ' : x.giu ? x.giu + ' đang giữ' : 'Chưa giao ai', icon: '🛵' }; })
        .concat([{ value: '', label: 'Xe riêng, không theo dõi', phu: 'Không tính vào lịch sử xe của tiệm', icon: '👤' }]), cpTay.xe, function (o) { cpTay.xe = o.value; ve(); });
    }
    if (e.target.closest('[data-t="loai"]')) {
      cpTayDoc();
      return sheet('Loại chi phí', (kq.loai_co || []).map(function (t) { return { value: t, label: t, icon: '⛽' }; }), cpTay.loai, function (o) { cpTay.loai = o.value; ve(); });
    }
    var cp = e.target.closest('[data-cp]');
    if (cp && laKt && !e.target.closest('a')) {
      var nm = cp.getAttribute('data-cp');
      return sheet('Xử lý ' + nm, [
        { value: 'duyet', label: 'Duyệt khoản chi này', icon: '👍' },
        { value: 'hoan_ung', label: 'Đã hoàn ứng (đưa tiền lại nhân viên)', icon: '✅' },
        { value: 'tu_choi', label: 'Từ chối', icon: '⛔' }
      ], null, async function (o) {
        var gc = o.value === 'tu_choi' ? (await hoiNhap('Lý do từ chối?', '') || '') : '';
        if (o.value === 'tu_choi' && !gc) return;
        busy(true);
        try { await api('vagabond.van_don.duyet_chi_phi', { name: nm, hanh_dong: o.value, ghi_chu: gc }); busy(false); toast('Đã cập nhật'); }
        catch (er) { busy(false); baoTin((er && er.message) || 'Lỗi'); }
        go(scrVdChiPhi, true);
      });
    }
  });

  var nl = document.getElementById('cptLuu');
  if (nl) nl.onclick = function () {
    cpTayDoc();
    var tien = parseFloat(cpTay.tien || 0) || 0;
    if (!cpTay.anh) return chup('hoa_don', 'anh');
    if (tien <= 0) return baoTin('Nhập số tiền đã nhé.');
    var f = cpTay; busy(true);
    (async function () {
      try {
        await api('vagabond.van_don.tao_chi_phi', { loai: f.loai, so_tien: tien, ngay: f.ngay || today(), so_hoa_don: f.shd, nha_cung_cap: f.noi, ghi_chu: f.ghichu, file_url: f.anh,
          xe: f.xe || '', so_km: f.km || '', so_lit: f.lit || '', hang_muc: JSON.stringify(f.hm || []), anh_km: f.anh_km || '' });
        busy(false); toast('Đã gửi, chờ Thu mua/Kế toán duyệt'); if (cpTay === f) cpTay = null;
      } catch (er) { busy(false); return baoTin((er && er.message) || 'Lỗi khi lưu'); }
      if (conMo()) go(scrVdChiPhi, true);
    })();
  };
}

var APPVER = '1421';
function freshN() { try { return parseInt(sessionStorage.getItem('vgb_fresh') || '0', 10) || 0; } catch (e) { return 0; } }
function setFreshN(n) { try { sessionStorage.setItem('vgb_fresh', String(n)); } catch (e) { } }
function clearFresh() { try { sessionStorage.removeItem('vgb_fresh'); } catch (e) { } }
function hardNav() { window.location.replace(location.pathname + '?v=' + APPVER + '&t=' + (new Date()).getTime()); }
/* v619: đăng nhập xong thì tải lại ĐÚNG chỗ nhân viên định mở (link trong tin
   Zalo, màn đang dùng khi phiên hết), giữ cả tham số như ?mo=<mã phiếu>.
   Không có đích hợp lệ thì như cũ. */
function hardNavDich() {
  var d = '';
  try { if (window.vgbLayDich) d = window.vgbLayDich(); } catch (e) { d = ''; }
  if (!d) return hardNav();
  window.location.replace(d + (d.indexOf('?') >= 0 ? '&' : '?') + 'v=' + APPVER + '&t=' + (new Date()).getTime());
}
function goFresh() {
  var n = freshN();
  if (n >= 2) return false;
  setFreshN(n + 1);
  hardNav();
  return true;
}
function napAgain(ms) { return new Promise(function (res) { setTimeout(res, ms); }); }
async function whoAmI() {
  try {
    var r = await fetch('/api/method/frappe.auth.get_logged_user', { credentials: 'same-origin', headers: { 'Accept': 'application/json' } });
    if (!r.ok) return '';
    var j = await r.json();
    return j && j.message ? j.message : '';
  } catch (e) { return ''; }
}
function adopt(u) {
  S.user = u; S.me.user = u;
  try { if (window.frappe) { if (!frappe.session) frappe.session = {}; frappe.session.user = u; } } catch (e) { }
}
/* Xin quyen thong bao SAU khi da vao duoc man hinh chinh.

   Khong await, va cham 1,5 giay: xin quyen la viec nen, hop thoai cua trinh
   duyet ma bat ngay luc app dang ve man hinh chinh thi vua che mat man vua
   de bi bam Chan theo phan xa. Ban than pwaXinQuyenThongBao con tu im lang
   neu app chua duoc them ra man hinh chinh.

   Ham nay ton tai vi ban v242 khai pwaXinQuyenThongBao ma khong cho nao goi. */
function pwaSauDangNhap() {
  /* v1008: chỉ đăng ký lại ngầm khi máy ĐÃ cho phép. Hỏi quyền ngay ở đây không có lượt bấm nên iPhone
     bỏ qua, nhân viên không bao giờ thấy hộp hỏi; việc hỏi nay do hộp qdNhac trên trang chủ làm. */
  try { setTimeout(function () { if ('Notification' in window && Notification.permission === 'granted') pwaXinQuyenThongBao(0); }, 1500); } catch (e) { }
  try { qdGan(); } catch (e) { }
  setTimeout(vgbNapHang, 2000);
}

async function __boot(){
  /* UI Nghe si cong nghe: nap lop ve moi (neu trang nay duoc bat) TRUOC lan ve dau. */
  try { uiBNap(); } catch (e) { }
  clearFresh();
  try {
    var real = await whoAmI();
    if (real && real !== 'Guest') {
      adopt(real);
      await reset(scrHome);
      /* F5 tai mot dia chi rieng thi mo dung man do, dung vang ve trang chu.
         Goi SAU reset(scrHome) de scrHome nam duoi cung chong, nut Back tu
         man do ve duoc trang chu chu khong thoat han khoi app. */
      try { vgbMoTheoDiaChi(); } catch (e) { }
      pwaSauDangNhap(); return;
    }
    if (real === 'Guest') { reset(scrLogin); return; }
    syncUser();
    for (var i = 0; i < 5 && (!S.user || S.user === 'Guest'); i++) { await napAgain(200); syncUser(); }
    if (S.user && S.user !== 'Guest') {
      await reset(scrHome);
      try { vgbMoTheoDiaChi(); } catch (e) { }
      pwaSauDangNhap(); return;
    }
    reset(scrLogin);
  } catch(e) { var el=document.getElementById('vgb'); if(el) el.textContent = 'Loi khoi dong: '+String(e.message||e); }
}
if (document.readyState === 'complete') { __boot(); } else { window.addEventListener('load', __boot); }
/* v596: than bo nghe nam o 01-khung-app.js (vgbXuLyPopstate), canh back() va nut
   nha, de MOI loi roi man qua cung mot cua hoi "chua luu". */
window.addEventListener('popstate', vgbXuLyPopstate);
try { history.replaceState({ vgbD: 0 }, '', location.href); } catch (e) { }


/* ---------- Van don: nguoi nhan, phan cong, va phieu in (02/08/2026) ---------- */
/* Tran thoi gian ngoai lanh, phai TRUNG voi DC_PHUT_NGOAI_LANH ben may chu.
   Lech hai ben thi man hinh hua mot dang ma to in ghi mot dang khac. */
var VD_PHUT_LANH = { 'Thường': 0, 'Mát': 120, 'Đông': 45 };
var vdBqChon = 'Thường';

async function vdSuaDieuChuyen(d) {
  var g = function (id) { var el = document.getElementById(id); return el ? el.value.trim() : ''; };
  /* Hang chip chu KHONG phai o xo danh sach: luat cua repo, va tren dien
     thoai ba lua chon bay san van nhanh hon mo mot cai xo. */
  vdBqChon = d.bao_quan || 'Thường';
  var oBq = kmHangChip([['Thường', '📦 Thường'], ['Mát', '❄️ Mát'], ['Đông', '🧊 Đông']].map(function (x) {
    return posChipNut('data-dcbq="' + x[0] + '"', x[1], vdBqChon === x[0]);
  }).join(''));
  var html = '<div class="card" style="padding:12px 14px">' +
    '<div class="sec" style="padding:0 0 6px">Hàng đi mấy thùng</div>' +
    '<input class="hin" id="dcKien" type="text" data-oso="1" min="0" inputmode="numeric" value="' + (d.so_kien || '') + '" placeholder="Số kiện, số thùng">' +
    '<div class="sec" style="padding:10px 0 6px">Điều kiện bảo quản</div>' +
    oBq +
    '<input class="hin" id="dcPhut" type="text" data-oso="1" min="0" inputmode="numeric" value="' + (d.phut_ngoai_lanh || '') + '" placeholder="Số phút tối đa ngoài lạnh">' +
    '<div style="font-size:12px;color:#98a2b3;line-height:1.5;padding:2px 2px 0">Để trống ô phút thì máy tự đặt lại theo loại bảo quản: mát 120 phút, đông 45 phút.</div>' +
    '<div class="sec" style="padding:12px 0 6px">Người giao bên kho xuất</div>' +
    '<input class="hin" id="dcNg" value="' + h(d.nguoi_giao || '') + '" placeholder="Tên người giao">' +
    '<input class="hin" id="dcSg" value="' + h(d.sdt_giao || '') + '" placeholder="Số điện thoại">' +
    '<div class="sec" style="padding:12px 0 6px">Người nhận bên kho nhận</div>' +
    '<input class="hin" id="dcNn" value="' + h(d.nguoi_nhan || '') + '" placeholder="Tên người nhận">' +
    '<input class="hin" id="dcSn" value="' + h(d.sdt_nhan || '') + '" placeholder="Số điện thoại">' +
    '</div>' +
    '<button class="btn" id="dcLuu">Lưu</button>';
  var bd = frame('Thông tin điều chuyển', html);
  bd.addEventListener('click', function (e) {
    var c = e.target.closest('[data-dcbq]'); if (!c) return;
    vdBqChon = c.getAttribute('data-dcbq');
    /* Doi loai bao quan thi dat lai tran thoi gian theo loai moi, tru khi
       nguoi ta da tu go mot con so khac. */
    var op = document.getElementById('dcPhut');
    if (op && (op.value === '' || op.value === String(VD_PHUT_LANH[d.bao_quan] || 0))) op.value = VD_PHUT_LANH[vdBqChon] || '';
    d.bao_quan = vdBqChon;
    vdSuaDieuChuyen(d);
  });
  document.getElementById('dcLuu').onclick = async function () {
    var phut = g('dcPhut');
    busy(true);
    try {
      await api('vagabond.van_don.luu_dieu_chuyen', {
        name: d.name, so_kien: g('dcKien') || 0, bao_quan: vdBqChon,
        phut_ngoai_lanh: phut === '' ? null : phut,
        nguoi_giao: g('dcNg'), sdt_giao: g('dcSg'),
        nguoi_nhan: g('dcNn'), sdt_nhan: g('dcSn')
      });
      busy(false); toast('Đã lưu');
      go(function () { return scrVdView(d.name); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Lưu lỗi'); }
  };
}

/* Bo duoi cong ty cho ten kho ngan lai tren man hinh hep. Giu dung mot luat
   voi `_ten_kho_ngan` ben may chu, doi mot ben thi phai doi ca hai. */
function vdKhoNgan(t) {
  return String(t || '').trim().replace(/\s-\s(TVD|TV)$/, '');
}
function vdKhoiNhan(d) {
  var s = '';
  var khac = (d.nguoi_nhan || '') && ((d.nguoi_nhan || '') !== (d.khach || '') || (d.sdt_nhan || '') !== (d.sdt || ''));
  if (khac) {
    s += '<div style="font-size:13px;margin-top:2px">Người nhận: <b>' + h(d.nguoi_nhan) + '</b>'
      + (d.sdt_nhan ? ' · <a href="tel:' + h(d.sdt_nhan) + '">' + h(d.sdt_nhan) + '</a>' : '') + '</div>';
  }
  var t = [];
  if (d.goi_truoc) t.push(vdThe('#b45309', '📞 Gọi trước khi giao'));
  if (d.chup_truoc) t.push(vdThe('#7c3aed', '📷 Gửi ảnh trước khi giao'));
  if (t.length) s += '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px">' + t.join('') + '</div>';
  if (d.ghi_chu_in) s += '<div style="margin-top:8px;background:#f7f1e6;border-left:3px solid #c9a24b;padding:8px 10px;font-size:13px;white-space:pre-wrap">' + h(d.ghi_chu_in) + '</div>';
  return s;
}
function vdNutPhanCong(d) {
  var b = [];
  if (d.dia_chi || (d.lat && d.lng)) b.push('<button class="btn gh" data-va="chiduong" style="flex:1">' + vdAnhMap(20) + ' Chỉ đường</button>');
  if (isSales() && d.trang_thai !== 'Đã giao' && d.trang_thai !== 'Huỷ') {
    var ten = vdTen(d.shipper);
    b.push(d.diem_pickup
      ? '<button class="btn gh" data-va="phancong" style="flex:1">🏬 ' + h(vdDiemNgan(d.diem_pickup)) + '</button>'
      : '<button class="btn gh" data-va="phancong" style="flex:1">🛵 ' + (ten ? h(ten) : 'Phân công giao hàng') + '</button>');
  }
  if (!b.length) return '';
  return '<div style="display:flex;gap:8px;margin-top:10px">' + b.join('') + '</div>';
}

// Logo Google Maps ve bang SVG cho net o moi co, khong phai tai anh ngoai.
var VD_GMAP_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
  + '<defs><clipPath id="k"><rect x="3" y="3" width="42" height="42" rx="6"/></clipPath></defs>'
  + '<g clip-path="url(#k)">'
  + '<rect x="3" y="3" width="42" height="42" fill="#1B9E4B"/>'
  + '<polygon points="3,45 24,20 45,45" fill="#1A73E8"/>'
  + '<polygon points="3,33 25,3 34,3 3,45" fill="#FBD200"/>'
  + '<polygon points="30,3 45,20 45,45 21,45" fill="#E8EAED"/>'
  + '</g>'
  + '<path d="M33 4c-5 0-9 4-9 9 0 6.6 9 17 9 17s9-10.4 9-17c0-5-4-9-9-9z" fill="#F03127"/>'
  + '<circle cx="33" cy="13" r="4.2" fill="#9E1B14"/></svg>';
var VD_GMAP = 'data:image/svg+xml;utf8,' + encodeURIComponent(VD_GMAP_SVG);
function vdAnhMap(px) {
  return '<img src="' + VD_GMAP + '" alt="Google Maps" style="width:' + px + 'px;height:' + px + 'px;display:inline-block;vertical-align:middle">';
}
function vdTen(u) {
  if (!u) return '';
  var x = (vtShipper || []).filter(function (s) { return s.user === u; })[0];
  return x && x.ten ? x.ten : String(u).split('@')[0];
}
function vdDich(r) {
  if (r.lat && r.lng) return encodeURIComponent(r.lat + ',' + r.lng);
  return encodeURIComponent(r.dia_chi || '');
}
function vdMoDuong(dich) {
  var u = 'https://www.google.com/maps/dir/?api=1&travelmode=driving&destination=' + dich;
  var a = document.createElement('a');
  a.href = u;
  a.target = '_blank';
  a.rel = 'noopener';
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  setTimeout(function () { if (a.parentNode) a.parentNode.removeChild(a); }, 0);
}
function vdNutDong(r, chon) {
  if (chon) return '';
  var b = [];
  if (r.dia_chi || (r.lat && r.lng)) b.push('<button class="btn gh" data-di="' + vdDich(r) + '" style="width:auto;padding:3px 10px;line-height:0">' + vdAnhMap(24) + '</button>');
  if (isSales() && r.trang_thai !== 'Đã giao' && r.trang_thai !== 'Huỷ') {
    b.push('<button class="btn gh" data-pc="1" style="width:auto;padding:4px 10px;font-size:12px">🛵 ' + (r.shipper ? h(vdTen(r.shipper)) : 'Phân công giao hàng') + '</button>');
  }
  if (!b.length) return '';
  return '<div class="vdnutd" style="display:flex;gap:6px">' + b.join('') + '</div>';
}
var vdDaGanLamMoi = 0;
function vdDangOManDS() {
  return S.stack.length && S.stack[S.stack.length - 1] === scrVanDon;
}
var vdAnLuc = 0;
function vdTuLamMoi() {
  if (vdDaGanLamMoi) return;
  vdDaGanLamMoi = 1;
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { vdAnLuc = Date.now(); return; }
    /* Tren dien thoai, bang chon ngay cua he dieu hanh lam trang bi coi la an
       di. Neu ve lai man hinh ngay luc quay ve thi o ngay bi dung ve gia tri
       cu truoc khi kip bao da doi - do la ly do Loan Anh khong chon duoc ngay
       con anh Viet ngoi may tinh thi chon duoc. Chi lam moi khi that su roi
       di cho khac tren 20 giay. */
    if (Date.now() - vdAnLuc < 20000) return;
    if (vdDangOManDS()) go(scrVanDon, true);
    /* Màn Đơn hàng: đang mở bảng, đang chọn nhiều đơn hay đang sửa dở thì để yên. */
    if (!document.querySelector('.sh') && !sdd.chon && !vgbConDo(VGB_KHUNG_OPT || {})) sddTaiLai();
  });
  setInterval(sddTaiNen, 15000);
  setInterval(function () {
    if (!document.hidden && vdDangOManDS() && !isSales()) go(scrVanDon, true);
  }, 45000);
}

/* v612: màn gọi xe dùng chung cho Ahamove và GreenSM. Hai bên khác nhau ở
   ba cửa máy chủ (danh sách xe, báo giá, gọi xe) và ở việc GreenSM có môi
   trường thử: giá thử là giá giả nên hiện cảnh báo và khoá nút Gọi xe. */
var VD_GOI_XE = {
  Ahamove: { dv: 'vagabond.van_don.aha_dich_vu', gia: 'vagabond.van_don.aha_bao_gia', khoaAdd: 'requests_them' },
  GreenSM: { dv: 'vagabond.van_don.gsm_dich_vu', gia: 'vagabond.van_don.gsm_bao_gia', khoaAdd: 'addon_ids' }
};
var vdGxDv = {};
/* Xe tới đâu lấy bánh: bếp 307/1 hay một quầy. Dùng chung cho màn Gọi xe và màn Ghi cuốc xe. */
function vdCxDiem(ds, chon) {
  if (!(ds || []).length) return '';
  var dang = ds.filter(function (x) { return x.ma === chon; })[0];
  return '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Lấy hàng tại</div><div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + ds.map(function (x) {
    return '<button type="button" class="chip' + (x.ma === chon ? ' on' : '') + '" aria-pressed="' + (x.ma === chon) + '" data-gxlay="' + h(x.ma) + '" style="min-height:44px">' + h(x.ngan) + '</button>';
  }).join('') + '</div>' + (dang && dang.dia_chi ? '<div style="font-size:13.5px;line-height:1.45;color:#475467;margin-top:6px;overflow-wrap:anywhere">' + h(dang.dia_chi) + '</div>' : '');
}
async function scrVdGoiXe(name, kenh) {
  frame('Gọi xe ' + kenh, '<div class="emp"><div class="e1">⏳</div></div>');
  var cua = VD_GOI_XE[kenh];
  if (!cua) {
    frame('Gọi xe ' + kenh, '<div class="emp"><div class="e1">🔑</div><div>' + h(kenh) + ' chưa có API, đặt tay trên app của họ rồi ghi mã vào đơn.</div></div>');
    return;
  }
  var d, goi;
  try {
    d = await api('frappe.client.get', { doctype: 'Van Don', name: name });
    if (!vdGxDv[kenh]) vdGxDv[kenh] = await api(cua.dv);
    goi = vdGxDv[kenh];
    await vdNapDiem();
  } catch (e) {
    frame('Gọi xe ' + kenh, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>');
    return;
  }
  var dsDv = (goi && goi.dich_vu) || [];
  if (!dsDv.length) { frame('Gọi xe ' + kenh, '<div class="emp"><div class="e1">⚠️</div><div>' + h(kenh) + ' không trả về loại xe nào.</div></div>'); return; }
  var dangThu = !!(goi && goi.dang_thu);
  var chonDv = (goi && goi.mac_dinh) || dsDv[0].id;
  var chonAdd = {};
  /* lanGia: đổi xe, dịch vụ hay điểm lấy trong lúc hãng còn đang báo giá thì giá về sau là giá của lựa chọn cũ, bỏ. */
  var gia = null, dangTinh = false, lanGia = 0, boGia = function () { gia = null; dangTinh = false; lanGia++; ve(); };
  /* Đơn chở ra quầy cho khách lấy: không để sẵn điểm lấy trùng đúng quầy đó. */
  var diem = vtDiem || [], lay = d.diem_lay || 'SALES';
  if (d.diem_pickup && lay === d.diem_pickup) lay = (diem.filter(function (x) { return x.ma !== d.diem_pickup; })[0] || {}).ma || lay;
  var toi = d.diem_pickup ? 'Quầy ' + vdDiemNgan(d.diem_pickup) + (vdDiemDiaChi(d.diem_pickup) ? ', ' + vdDiemDiaChi(d.diem_pickup) : '') : d.dia_chi;
  function dvHienTai() { for (var i = 0; i < dsDv.length; i++) { if (String(dsDv[i].id) === String(chonDv)) return dsDv[i]; } return dsDv[0]; }
  function addChon() { return Object.keys(chonAdd).filter(function (k) { return chonAdd[k]; }); }
  function thamSo() { var t = { name: name, service_id: chonDv, diem_lay: lay }; t[cua.khoaAdd] = JSON.stringify(addChon()); return t; }
  function ve() {
    var dv = dvHienTai();
    var html = '';
    if (dangThu) html += '<div class="card" style="padding:10px 14px;background:#fff7e6;border:1px solid #f5c26b;line-height:1.5">🧪 <b>GreenSM đang chạy thử.</b> Giá dưới đây là giá giả, chưa gọi được tài xế thật. Gọi xe thật bằng Ahamove hoặc đặt tay.</div>';
    /* Không dùng lớp .row: giao diện mới căn lề khác nên chữ bị cắt mép trái (anh Việt chụp 01/01/2027). */
    var KH = '<div class="card" style="display:block;padding:12px 14px">';
    var dong = function (tt, dang, trai, phai, dau) {
      return '<div role="' + dau + '" aria-checked="' + !!dang + '" tabindex="0" data-phim="1" ' + tt + ' style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:48px;padding:4px 0;border-top:1px solid #eceff3;cursor:pointer;font-size:15px">' +
        '<span aria-hidden="true" style="flex:none;box-sizing:border-box;width:24px;height:24px;border-radius:' + (dau === 'radio' ? 12 : 7) + 'px;border:2px solid ' + (dang ? '#0b7c93' : '#98a2b3') + ';background:' + (dang ? '#0b7c93' : '#fff') + ';color:#fff;font-size:14px;font-weight:700;line-height:20px;text-align:center">' + (dang ? '✓' : '') + '</span>' +
        '<span style="flex:1;min-width:0;overflow-wrap:anywhere">' + trai + '</span>' + (phai ? '<span style="flex:none;color:#475467">' + phai + '</span>' : '') + '</div>';
    };
    html += KH + '<div style="font-size:15px"><b>' + (d.ma_don ? '#' + h(d.ma_don) : h(d.name)) + '</b> · ' + h(d.khach || 'Khách lẻ') + '</div>' +
      vdCxDiem(diem, lay) +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 4px">Giao tới</div><div style="font-size:14px;line-height:1.5;overflow-wrap:anywhere">' + h(toi || 'Chưa có địa chỉ') + '</div>' +
      (d.tien_thu_ho && !d.diem_pickup ? '<div style="margin-top:8px"><b>Thu hộ (COD): ' + money(d.tien_thu_ho) + ' đ</b></div>' : '') + '</div>';
    html += '<div class="sec">Loại xe</div>' + KH + dsDv.map(function (x) {
      return dong('data-dv="' + h(x.id) + '"', String(x.id) === String(chonDv), h(x.ten), '', 'radio');
    }).join('').replace('border-top:1px solid #eceff3;', '') + '</div>';
    html += '<div class="sec">Dịch vụ thêm, ' + h(kenh) + ' tính thêm tiền</div>' + KH + ((dv.addon || []).length ? dv.addon.map(function (r) {
      return dong('data-add="' + h(r.id) + '"', chonAdd[r.id], h(r.ten), r.gia ? '+' + money(r.gia) + ' đ' : '', 'checkbox');
    }).join('').replace('border-top:1px solid #eceff3;', '') : '<div style="font-size:14px;color:#475467">Loại xe này không có dịch vụ thêm.</div>') + '</div>';
    html += '<div class="card" style="padding:12px 14px;margin-top:10px">' +
      (dangTinh ? '<div style="color:#6b7280">Đang hỏi giá ' + h(kenh) + '...</div>' :
        (gia === null ? '<div style="color:#6b7280">Bấm Xem giá để ' + h(kenh) + ' báo cước.</div>' :
          '<div style="font-size:17px"><b>Cước: ' + money(gia.tong) + ' đ</b>' + (gia.km ? ' <span style="color:#6b7280;font-size:13px">· ' + num(gia.km) + ' km</span>' : '') + (dangThu ? ' <span style="color:#b45309;font-size:13px">· giá thử</span>' : '') + '</div>')) +
      '</div>';
    html += '<button type="button" class="btn gh" data-gxghi="1" style="min-height:44px">Đã đặt trên app, ghi cuốc xe</button>';
    /* v616 (Codex #499 4395961827): đang hỏi giá mới thì khoá Gọi xe, kẻo xác nhận cước cũ. */
    var khoaGoi = gia === null || dangThu || dangTinh;
    var ft = '<button class="btn gh" id="gxGia" style="flex:1">Xem giá</button>' +
      '<button class="btn" id="gxDat" style="flex:1"' + (khoaGoi ? ' disabled' : '') + '>Gọi xe</button>';
    var b = frame('Gọi xe ' + kenh, html, { footer: '<div style="display:flex;gap:8px">' + ft + '</div>' });
    b.addEventListener('click', function (e) {
      if (e.target.closest('[data-gxghi]')) return go(function () { return scrVdCuoc(name, kenh); }, true);
      var lEl = e.target.closest('[data-gxlay]');
      if (lEl) { lay = lEl.getAttribute('data-gxlay'); return boGia(); }
      var dvEl = e.target.closest('[data-dv]');
      if (dvEl) { chonDv = dvEl.getAttribute('data-dv'); chonAdd = {}; return boGia(); }
      var adEl = e.target.closest('[data-add]');
      if (adEl) { var k = adEl.getAttribute('data-add'); chonAdd[k] = !chonAdd[k]; return boGia(); }
    });
    document.getElementById('gxGia').onclick = async function () {
      var lan = ++lanGia, moi = null;
      dangTinh = true; ve();
      try { moi = await api(cua.gia, thamSo()); }
      catch (e2) { if (lan === lanGia) baoTin((e2 && e2.message) || (kenh + ' không báo giá được')); }
      if (lan !== lanGia) return;
      gia = moi || gia; dangTinh = false; ve();
    };
    document.getElementById('gxDat').onclick = async function () {
      if (gia === null || dangThu || dangTinh) return;
      /* Chốt bản giá người dùng đang xác nhận: giá mới về trong lúc hộp xác nhận còn
         mở thì vẫn gửi mã của bản đã xác nhận, máy chủ sẽ bắt xem lại. */
      var giaChot = gia;
      if (!await xacNhan('Gọi xe ' + kenh + ' cho đơn này, cước ' + money(giaChot.tong) + ' đ?')) return;
      busy(true);
      try {
        /* v616 (Codex #499 4395850127): gửi kèm mã bản giá đang hiện, để máy chủ không
           đặt theo bản giá người khác vừa xem lại cho cùng đơn. */
        var kqX = await vdGoiThay('vagabond.van_don.book_xe', { name: name, kenh: kenh, service_id: chonDv, requests_them: JSON.stringify(addChon()), ma_gia: giaChot.ma_gia || '', diem_lay: lay }, vdThay(d));
        busy(false); if (kqX) toast('Đã gọi xe, ' + kenh + ' đang tìm tài xế');
        go(function () { return scrVdView(name); }, true);
      } catch (e3) { busy(false); baoTin((e3 && e3.message) || 'Gọi xe lỗi'); }
    };
  }
  ve();
}
/* Ghi rõ đang phân công đơn nào ở đầu bảng, để không chọn nhầm khi nhiều đơn trùng tên khách. */
function vdGhiDonNao(d) {
  var ds = document.querySelectorAll('.shh'), dau = ds[ds.length - 1];
  var chu = [d.khach, sddGioGon(d.gio_giao || d.tag_gio), d.ma_don].filter(Boolean).join(' · ');
  if (!dau || !chu) return;
  dau.insertAdjacentHTML('afterend', '<div data-donnao style="padding:10px 16px 0;font-size:14px;line-height:1.5;color:#475467"><b style="color:#1d2939">' + h(chu) + '</b>' +
    (d.dia_chi ? '<div style="overflow-wrap:anywhere">' + h(d.dia_chi) + '</div>' : '') + '</div>');
}
var VD_APPS = [
  { ten: 'Ahamove', api: 1, anh: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAMAAABiM0N1AAAAkFBMVEX///////7+/////v7//v3+/v/+/v7//fz9/v79/f78/f39/Pz/+vf6+/z+9/P19/n38vDq7vLm4+Tj2NXAzdrDwcX/nGGar8SAm7b/jUf/hj7/gjb/gTL/gDP8gDP/fzP/fzL/fzH7fzL/fC7/eir/dyV9hJNhgqNMbpMzXYggTHsOP3ICNGoALWUAKmMAJF4QARquAAADF0lEQVR42u1Wf5OaMBAN4oEyQC4xJRGPFkSbHwT4/t+uu6jt6c10Dq//leeEkBhf3r7sZiRkwYIFC/5LhHG8/ic0U/dlqpCQ192Of5kpJGlRns5NsfsCUxAE63VenNuqqs7t80zh9CzOh6qu68NpnwfBk0xpnqe706FGNIfzjsTPsKzJrizL/aGpJiKQVDyhKAiDOECisq1vqFo+26XrzjGGdr6GVh/OxfzYwJ0rwOumPjbN8a067dO5p/Va/gaEdrTueHTm7ftpZgYA0f6Ctm2rG9HPt2dii/M0Tddw9HhkzXcMrWmqtsxn2o1m5/nrHvXUP6oJmAHzUynMi7o8tD+QpzlNmIiKa7p/XhFUannR0xyKCXB48P46kwkzoJiKA8IJYkAAefBMbDFBp6sKajUNwyC4jKFM1rOvxf25RWuuGsJ1Ok3AcKZLcbEvMJVuOQg1DEbti2dMQtw5EsefqZFNkly6iLy77IM/nqxRShg8ddE+XEDBhwtp9eFXL4RLEZEIOgaDT+IjD4kiM3hBMqJGuc2mmWQTbWA+gli3W+RebeF1tcHQ4bHCSUofeLZEdJ1XSDTIaafto4XwASQ3HdOISUlJ9H5ZAgTKObpBIiGQhwnOOOWcC5YIgeszIRhMM0IyznFEuQIj7ogItR3TAzAo73qvMyK7oXNe2K4brO17ywm3/dBJ4S19kYPmdhicuOzwXpAYNDZQ1DtlByF6J7UHot4Y77UZNbW9Vq4XBraz0PVKdu7RooTo3mrTOY5mY1OoTvegiNHOZcwb3IqIXotRi94I76S0sDa5N5I573vfeYkeJXKUuoe/DcBmHcvAO9YZAb8i0FPnDPjonXXWPhAlBIKGeKU306kBkRw1E+iRY3QisrxzgulRgYudYwzUU6XurV5F1I4C3+zIMTQ5qsyMHYjE0DKwgnlHJEgeDX3h3aDIZWRZFN1HZnS2TbIXacU3K4gAyVQZpTTXmmZaZxQWEKHNlDbKcEw8bVT2cPafQ3StpfejD7hUPoEawOqH6oCGiPCLW9vixLQ4In9GCxYsWLDg7/gF2A1dchuCKjkAAAAASUVORK5CYII=' },
  { ten: 'GreenSM', api: 1, nen: '#00A94F', chu: '#FFFFFF', nhan: 'GSM' },
  { ten: 'Grab', api: 0, anh: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAMAAABiM0N1AAAAkFBMVEX///////7+///+//79//7+/v79/v38///8/v78/v38/vz7/vz6/vz6/fv2/Pnx+/bs+fLi9uvb9ObP8N7H7tjA7NO26Muk4r6V3rSL2quE2Kd71aB005xu0plsz5Rnzo9dzIxZyYRPxn5GxXtIwnQ9wXM0v280vGcou2Yjt10XtVkMsE4ArEQAqT4AqDoApDMl1P0BAAAEQElEQVR42u1WiY6jOBCtxYQdQsIVwBzmMpjDgPn/v9ty0t3T3TudtDTSaKXNk5KyDSm/eq6qGOCJJ5544n8Bw/jyAfm+F2LbANbR+l029tvXLx7leR3B97awwMu6QYgqAvI5WBvqZkzg+D0+ydyXjLF6jNGpaROwbLAPAAc0UNV9onezH/uhS8bGcZh4GcJBB4FUkJrronHQ0RiB53wV+xtMEi5pNya+F9A+BgeCSghOIe2nSaRgQt0mTEwDj3F8n1DDq/Fl4loQSc7KOm1nVpZs5ieDpd1QVGUls7uSG4Y75TICh5xc1z053lSV05RlczoOw5jODMKxYRi3SJfkXnQEwqmYXAJe2/f9yJKpmEMrlJlMAdI5k17b1jOK1Agm7gVn4o7FdMaocsbymme8Rw9UNC04DvC6L3ghA01lZGMA5A4jb85laBGPj+OY11nbUxMyzrOzc7SLlmepTC9n0zm0lbjcU8mGruYt5onvXaaqTnlPMSbR1poRQ7dz3BRwfsgILCNe6Fz5AIGoeHpzFEot7Q+/QoHyPJMx/J2PhbhfKRaUM+UT7+c6l17eYg6doOkz2fdN2aBiHU9n3o9UJg9y0oRyqbTUDe7MuKDgWN4g8rLK6nakf/kTjlkhi0e5DQeI+SjEWAdg0LyI4UDgVAxirNIMZ+CyUYzo/6vAyA3X6MANw/O7ctKrYfA2dvTY/E4juXo44qvEssit1aExreuM6Kfml3E5vu9p3AgbhBj/YvyzkAj5On0uUi6I2bePN1LXvR3HfmF0HeD8SG5Tx3l54Ug+OopWKRCd9ybKq5rW68h4nZO3A/4Fo2hrr6OQYqchENPQAI8yRl0gBwjSnKLASVGmge7FtGBZCODjC+mHBH/nSG6Yy3STIUST2pQa8QeJVNvOznzDBcyuYFBq3TvsFArXG2x/Hxx1l+gSBRCvMgiXJQZ/2po4btXgevNaJllQ7CKJ2Dad872NojSDUtVRlKXvM0prpLEXBPK96/YMCFVcC9Op5LJ1OPKWWW/dbFGhmJbSaFTu/Vujdaqqqk6wytt1bZwzMEWN8xnSPYtVSdxjtEjedXxS9LKoReQ+JOsmReaB8SuNsETTdc2wU5QqsU8nm6ocHeE8wuRATHMCcT2tSng3y913afXTkal/sCwRoKNCL5Q71Y5O4C/SfzvxH+Gwxfr1cFov78pXh9ZdNEx3UJSqyYNqXVPfT9fFTxQD5wc0qot8/5IFEQ29QGxRRAMvGD45ipUWe1vDdkdqzd651So2KdVKge7YIE2Cp75Kuaog3Re5KGEXaDG087tywqZfVxosqhm2R581IVMJHQa8MhgX7G42pp2Pd4KhTSDIO2xKvhEWYtJiP7jooNjw4V5CPlnjk32Z2Te8luvt1JxrSzFuvQSILlBc0E1Ff8wX++C/WzOyf//uRyCIHkb/h2Ha/y0+TzzxxBN/HP8AE5lzqxH/g6sAAAAASUVORK5CYII=' },
  { ten: 'BE', api: 0, anh: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAMAAABiM0N1AAAAkFBMVEX/zQz/yhD/yRD/yA3/yAD4yBH/xw//xwb7xxP+xRj/xBn+xBv+xBr+xBn/xBj+xBj/xhX/xBf+xBf/xg3/xgz+xg39xB39xBv9xBr9xBj4xBj9wxn8wxr8wxn8wxj8whr7whrqvyHTti20qUJmh3QzdJsXa68XaK0SaLIRZ7MNZrYIY7oJYbMBYL8JUpwEQ40ERo27AAACN0lEQVR42u2XDW/bIBCGgXaquzSJ46Zd8ceKOSBgwP7//26H205rJ60hiSZV8imKuCh6DHf33hlyfSEjC2gBLaD/Crrf7x8e9ifY/XvQzeruRFvdvAettxXn1Tbf1n+Dnn4soK8M2qVS2J0N4mWv0fqSnwnqyn7w3smyOx9knDOXAQ3DJUGiE+INxnEtWn4SqLqllJWdSL8Jzii5YjvB80E96SXInl01vGloIQFA1mTTZoNAjeMYDhrY7paCdjHGQauaiTyQs9M0jeMhxKjqWgXvjDHWRy3Zcx7IzaBgjY1aTeMBIQkWP2bzKBDWd/DW+nEag9dKO29N1AXPPRr0ZQ0aSbjWULBS6ogkICIDZMMkyebnlvRIciM6dV2zb9obr4smAzQ/mG+5IBCtC+mUsw0OC+PPKH0eI1mkv3fVS8AwSLM55wbJ2nytNWV/GKxLaXszfyyI73o9WA9z6YlCBpdS+LojtEEeeTTeMhVNVCTpVBAVrPM6KQQ1Mn93G35cq50DbL1ihBGKxegcOuSaEIJiY4xtju3ZvKpTzqPGp+sRT4XRxvIGUFHXpWiPb/4tAz/gnlCnKNxpst7MTkS59BXPGEeCwoBFbMwhcQDM7MyqhQ/y/2SuCSo17sGHMGqgTKrk4AebSps3IAVjoJRWCgr6LEoqX5yaNbmTtm1YyhChDfafDh2anO8if2TzVrRNK167NC66387yNrKA/gF6ugRodbd+fFyff4W42KVmuUEuoAX0VUC/AHYG+ERa95YPAAAAAElFTkSuQmCC' },
  { ten: 'Lalamove', api: 0, anh: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAMAAABiM0N1AAAAkFBMVEX9rCHnmh7WjhzKhRv8cifKfBu4eRipcBb1bCXraCTeYyK9ZByibRaXZRTAVh63URyyTxylSRmKURSVQxeEOxVtRw9ePg14NRNbNA5qLxFKLQtYJw5QIw1IIgtDHgs2IwcvGwctFAceEAUXDAMWCgQQCQMIAwEEAgEDAgACAgADAQACAQECAQABAQABAAAAAADZNdywAAAB/0lEQVR42u2V2Y7jIBBF8b4o3u04eA8OsZMB6v//bspJpPT0rErnYR5AQsZIHOpWXYDAmxrRIA3SIA3SIA3SoH8FyfeAlPhCREKoB+W6ALBpVa+BthjkFRdv68+05uolkMK13WkbLcBpEZfLq9KUZHVRd0wBj227hOWWJYEhittI4ketl1uXqxIrCKzHqi5CiB+lSTi1tCzLvveDcL7L+pM4+ftkw0zbtg6CwM7gXAzblnXCoC0xdzDFFJjn8ZPnzTxynAZ2BxDRIXdc93hL8LP8qIrSvrQDewAWDJitIfBbSDPUKRM/gYYQtifGbLljTpi1k3tjNKqx4ffQnz4SuG9ap3ayITiaIK6zEmK6nKGNuxAq02pc02sIh7NxyF0wqyPJ8+Ye0EdDSozEt0MmgMb424dlkC3hEe0QF7F/inZbiyoTYCLT3mlMWRlV3qifQFfR2n42o6gs7NpjWLMinGzaTnXIOr+zKo80ZjWRarRcGA1jD545jvOjKE+QUiIOh83jUCZJ2mYcpmJI05gWLUDRRVPl8d0Ie8fJOcxe9A1y17UauHwCXaELT7DIX9VYqg+p/NuhFdekh+UxxKOHhw+7uDWcUkKiDy8SVilXCeqy4iQaUn4GCegLWN5wH6lzyaT8OghrfwT1phtSvumqVfo50iAN0iAN0iAN+m9B3wHXSpRqyofP9gAAAABJRU5ErkJggg==' }
];
/* ---------- Ghi cuốc xe đặt ở app của hãng (anh Việt 01/01/2027) ----------
   Be, Grab không gọi từ đây được; Green đặt trên app của Green mới áp được mã giảm giá. Sales đặt bên đó, chụp màn hình,
   hệ thống đọc mã cuốc, cước, mã giảm giá và dò từng điểm ra từng đơn. Luật chia cước, khớp sao kê nằm ở cuoc_ngoai.py. */
/* Chọn hãng xong thì mở đúng chỗ: Ahamove gọi thẳng, hãng khác ghi cuốc. */
function vdMoXe(name, app) { return go(function () { return app === 'Ahamove' ? scrVdGoiXe(name, app) : scrVdCuoc(name, app); }); }
function vdChonXe(name) {
  sheet('Xe của hãng nào', ['GreenSM', 'BE', 'Grab', 'Ahamove', 'Lalamove'].map(function (t) {
    return { value: t, label: t, img: vdLogoApp(vdApp(t)), phu: t === 'Ahamove' ? 'Xem cước rồi gọi xe ngay từ đây' : VD_PHU_NGOAI };
  }), null, function (o) { vdMoXe(name, o.value); });
}
/* Cuốc chỉ biết qua link dán, cùng luật la_link ở máy chủ. */
function vdXeQuaLink(d) { return !!d.cuoc_ngoai || d.kenh !== 'GreenSM'; }
/* Tài xế GreenSM, Be của cuốc đang gắn (máy hỏi hãng mỗi phút, tai_xe_gsm.py). null khi chưa có, hay là của cuốc cũ. */
function vdTaiXe(d) {
  var t = null;
  try { t = JSON.parse(d.tai_xe || 'null'); } catch (e) { t = null; }
  return t && t.tt && t.cuoc && t.cuoc === String((vdXeQuaLink(d) ? d.tracking_url : d.booking_id) || '') ? t : null;
}
/* dong(nhan, chu): cách vẽ một dòng của màn đang dùng. Một hàm cho chi tiết vận đơn và bảng xem đơn ở màn Đơn hàng. */
function vdDongTaiXe(d, dong) {
  var t = vdTaiXe(d), chay = d.trang_thai === 'Đang giao';
  if (!t) return d.kenh === 'GreenSM' && chay && d.booking_id && !vdXeQuaLink(d) ? dong('Tài xế', 'Đang hỏi GreenSM, khoảng một phút nữa có tên và số điện thoại') : '';
  /* Link khớp đơn thì máy tự đổi đơn theo hãng (tai_xe_gsm.theo_don). Còn Đang giao mà hãng báo kết thúc là máy chưa chắc: nhắc người bấm. */
  var nhac = !chay || !vdXeQuaLink(d) ? '' : { xong: 'Hãng báo đã giao. Kiểm rồi bấm Đã giao.', hong: 'Hãng báo không giao được. Gọi tài xế để hỏi.', huy: 'Hãng báo chuyến đã huỷ. Gọi xe khác rồi sửa cuốc xe.', kiem: 'Cuốc này có điểm không giao được. Hỏi tài xế đơn này đã giao chưa.' }[t.viec || (t.kiem ? 'kiem' : '')] || '';
  return (nhac ? '<div style="margin:6px 0;padding:10px 12px;border-radius:12px;background:#fff7e6;color:#7a4b00;font-size:13.5px;font-weight:700;line-height:1.45">' + nhac + '</div>' : '') + dong('Tài xế', [t.ten ? '<b>' + h(t.ten) + '</b>' : '', t.bien ? '<span style="white-space:nowrap">' + h(t.bien) + '</span>' : '', h(t.xe || '')].filter(Boolean).join(' · ')) +
    dong('Tình trạng', h(t.tt || '') + (chay && t.luc ? ' <span style="color:#475467">(lúc ' + h(t.luc) + ')</span>' : '')) +
    dong('Điện thoại', t.sdt ? '<a href="tel:' + h(t.sdt) + '" data-goitx="1" style="display:inline-flex;align-items:center;min-height:44px;margin:-6px 0;font-weight:700">📞 Gọi tài xế ' + h(t.sdt) + '</a>' : '');
}
/* Khối cuốc xe trong chi tiết vận đơn. quyen: người xem là Sales hoặc Kế toán. */
function vdKhoiCuoc(d, quyen) {
  if (!vdLaBookApp(d) && !d.cuoc_ngoai) return '';
  var con = quyen && !d.da_doi_soat && d.trang_thai !== 'Huỷ', dong = function (t, v) { return v ? '<div style="display:flex;gap:10px;padding:3px 0;font-size:14px"><span style="flex:none;width:104px;color:#475467">' + t + '</span><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + v + '</span></div>' : ''; };
  var nut = function (k, chu, chinh) { return '<button type="button" class="btn' + (chinh ? '' : ' gh') + '" data-va="' + k + '" style="min-height:44px;margin-top:8px">' + chu + '</button>'; };
  var goi = !d.cuoc_ngoai && d.booking_id, h1 = '<div style="font-weight:700;font-size:15px;margin-bottom:4px">🚕 Cuốc xe ' + h(d.kenh) + '</div>', ra = '';
  if (d.cuoc_ngoai) {
    var chung = Number(d.cuoc_da_ghi) && Number(d.cuoc_tong) !== Number(d.phi_giao);
    ra = dong('Mã cuốc', d.booking_id ? '<b>' + h(d.booking_id) + '</b>' : '<b style="color:#b45309">Chưa ghi</b>') +
      dong('Cước', Number(d.cuoc_da_ghi) ? '<b>' + money(d.phi_giao) + ' đ</b>' + (chung ? ' là phần của đơn này, cả cuốc ' + money(d.cuoc_tong) + ' đ' : '') : '<b style="color:#b45309">Chưa ghi</b>') +
      dong('Được giảm', Number(d.cuoc_giam) ? money(d.cuoc_giam) + ' đ cả cuốc' : '') + dong('Mã giảm giá', h(d.ma_giam_gia || '')) +
      dong('Link tài xế', d.tracking_url ? '<a href="' + h(d.tracking_url) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;min-height:44px;margin:-11px 0">Theo dõi tài xế</a>' : '<span style="color:#b45309">Chưa dán, khách chưa xem được tài xế</span>') +
      vdDongTaiXe(d, dong) + dong('Lấy hàng tại', d.diem_lay ? h(vdDiemNgan(d.diem_lay)) : '') +
      (d.anh_cuoc ? '<div style="display:flex;gap:10px;padding-top:8px">' + String(d.anh_cuoc).split('\n').map(function (u) { return oTep({ url: u, ten: 'Ảnh cuốc xe', anh: 1, co: 76, mo: 'data-cxxem="' + h(u) + '"' }); }).join('') + '</div>' : '') +
      (con ? nut('cuoc', 'Sửa cuốc xe') : '');
  } else if (goi) {
    ra = dong('Mã cuốc', '<b>' + h(d.booking_id) + '</b>' + (d.tracking_url ? ' · <a href="' + h(d.tracking_url) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;min-height:44px;min-width:44px;margin:-11px 0">theo dõi</a>' : '')) +
      vdDongTaiXe(d, dong) + dong('Cước', '<b>' + money(d.phi_giao || 0) + ' đ</b>') + (con ? nut('phi_book', 'Sửa cước') : '');
  } else {
    ra = dong('Cước', Number(d.phi_giao) ? '<b>' + money(d.phi_giao) + ' đ</b>, chưa có mã cuốc' : '') +
      (Number(d.phi_giao) ? '' : '<div style="font-size:14px;line-height:1.5;color:#93370d">Chưa ghi cuốc nào. Ghi lại để sao kê của hãng về là khớp được.</div>') +
      (con ? (d.kenh === 'Ahamove' && d.trang_thai !== 'Đã giao' && isSales() ? nut('goixe', 'Gọi xe Ahamove', 1) + nut('cuoc', 'Đã đặt trên app, ghi cuốc') : nut('cuoc', '📷 Ghi cuốc xe', 1)) : '');
  }
  return '<div class="card" data-vdcuoc="1" style="display:block;padding:12px 14px">' + h1 + ra + '</div>';
}
/* vdCxMang: link, ảnh vừa dán nhầm ở đơn khác, mang sang đúng đơn. Dùng một lần. vdCxVua: màn vừa nhận cuốc mang sang, phần 48 ghi bản nháp ngay. */
var vdCx = null, vdCxVe = null, vdCxNghe = 0, vdCxMang = null, vdCxVua = null;
/* Trang đặt giao hàng trên web của hãng (anh Việt 01/01/2027: "chọn app nào thì nhảy ra link web đặt xe của app đó").
   GreenSM, BE chưa thấy hãng công bố trang đặt giao hàng trên web: có thì thêm một dòng ở đây. */
var VD_WEB_HANG = { Grab: 'https://express.grab.com/', Lalamove: 'https://web.lalamove.com/' };
function vdCxDocKhay() { return typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.readText ? navigator.clipboard.readText() : Promise.reject(new Error('khong doc duoc')); }
/* Chỉ tự đọc khay nhớ khi người dùng đã cho phép trình duyệt từ trước: không tự bật hộp xin quyền. */
async function vdCxDuocDoc() { try { return (await navigator.permissions.query({ name: 'clipboard-read' })).state === 'granted'; } catch (e) { return false; } }
/* THUẦN: đơn nào đang được chọn vào cuốc, tìm nhanh theo mã vận đơn. */
function vdCxDon(c, name) { return c.dl.don.filter(function (x) { return x.name === name; })[0] || { name: name, ma: name, khach: '', dia_chi: '', gio: '' }; }
/* THUẦN: gộp điểm giao của hai lần đọc CÙNG một cuốc. Chung một đơn là cùng một điểm: thêm đơn còn thiếu vào điểm đó, km của chặng giữ một lần. */
function vdCxGopDiem(moi, cu) {
  var ra = moi.map(function (p) { return Object.assign({}, p, { don: (p.don || []).slice() }); });
  cu.forEach(function (p) {
    var trung = ra.filter(function (x) { return x.don.some(function (n) { return p.don.indexOf(n) >= 0; }); })[0];
    var them = p.don.filter(function (n) { return !ra.some(function (x) { return x.don.indexOf(n) >= 0; }); });
    if (trung) { trung.don = trung.don.concat(them); trung.km = trung.km || p.km; } else if (them.length) ra.push(Object.assign({}, p, { don: them }));
  });
  return ra;
}
/* THUẦN: đưa kết quả đọc ảnh hoặc đọc link vào phiếu đang ghi. Ô nguồn không có thì giữ cái đang có, không xoá chữ người đã gõ. */
function vdCxDien(c, kq) {
  ['ma', 'ma_giam', 'diem_lay'].forEach(function (k) { if (kq[k]) c[k] = kq[k]; });
  if (kq.hang) c.kenh = kq.hang;
  ['tra', 'giam'].forEach(function (k) { if (kq[k] !== null && kq[k] !== undefined) c[k] = kq[k]; });
  c.huy = kq.da_huy; c.khac = '';
  var co = function (n) { return c.don.some(function (x) { return x.name === n; }); };
  /* Lần đọc trước của cùng cuốc này, bỏ đơn người bấm đã gỡ. */
  var truoc = c.diemDoc && (!c.diemDoc.ma || !kq.ma || vdCxCungMa(c.diemDoc.ma, kq.ma)) ? c.diemDoc.ds.map(function (p) { return Object.assign({}, p, { don: p.don.filter(co) }); }).filter(function (p) { return p.don.length; }) : [];
  var diem = vdCxGopDiem(kq.diem || [], truoc);
  c.diemDoc = { ma: kq.ma || (c.diemDoc || {}).ma || '', ds: diem.filter(function (p) { return p.don.length; }) };
  c.cho = [];
  diem.forEach(function (p, i) {
    if (p.khac) c.khac = p.dia_chi;
    (p.don || []).forEach(function (n, j) {
      /* Hai đơn cùng một điểm dừng: km của chặng tính một lần, chia đôi cho hai đơn. */
      var km = (Number(p.km) || 0) / p.don.length;
      if (co(n)) c.don.forEach(function (x) { if (x.name === n) x.km = km; }); else c.don.push({ name: n, km: km });
    });
    if (!(p.don || []).length) c.cho.push({ so: i + 1, dia_chi: p.dia_chi, ten: p.ten, km: p.km, gan: p.gan || [] });
  });
  c.sodiem = diem.length;
  return c;
}
/* THUẦN: danh sách không rõ độ dài thì vài mục đầu rồi đếm phần còn lại, khung nhắc không đẩy nút xuống dưới. */
function vdCxGon(ds, noi) { return ds.slice(0, 2).join(noi) + (ds.length > 2 ? ' và ' + (ds.length - 2) + ' đơn nữa' : ''); }
/* THUẦN: gộp kết luận của LINK và của ẢNH, mỗi bên giữ riêng ở c.so: bỏ ảnh hay dán link khác không làm mất cảnh báo của bên kia.
   Trả {k, lac, tu, hoi}: khung hiện bên đáng ngờ hơn, còn lúc lưu hỏi đủ cả hai. Link mới mà chưa kiểm được thì coi như chưa đọc. */
function vdCxKet(c, name) {
  var so = c.so || {}, hang = { do: 3, vang: 2, xanh: 1, xam: 0 }, hoi = [];
  var ds = [['link', so.link || (c.link && c.link !== c.linkCu ? { soi: { tu: 'link', doc: 0, diem: [], trung: [] } } : null)], ['anh', so.anh]].filter(function (x) { return x[1]; }).map(function (x) {
    return { tu: x[0], lac: x[1].lac || null, k: vdCxSoi(Object.assign({}, c, { soi: x[1].soi, lac: x[1].lac || null }), name) };
  }).filter(function (x) { return x.k; });
  ds.forEach(function (x) { if (x.k.hoi && hoi.indexOf(x.k.hoi) < 0) hoi.push(x.k.hoi); });
  /* Link một cuốc, ảnh một cuốc: khách sẽ xem tài xế này mà cước tính theo cuốc kia. */
  var m1 = (so.link || {}).ma, m2 = (so.anh || {}).ma;
  if (m1 && m2 && !vdCxCungMa(m1, m2)) hoi.push('Link và ảnh là hai cuốc khác nhau: link mã ' + m1 + ', ảnh mã ' + m2 + '.');
  var dau = ds.slice().sort(function (a, b) { return hang[b.k.mau] - hang[a.k.mau]; })[0] || { k: null, lac: null, tu: '' };
  return { k: dau.k, lac: dau.lac, tu: dau.tu, hoi: hoi };
}
/* THUẦN: hai mã cùng một cuốc, bỏ dấu gạch và hoa thường như khoa_ma ở máy chủ. */
function vdCxCungMa(a, b) { var g = function (v) { return String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); }; return !!g(a) && g(a) === g(b); }
/* THUẦN: kết luận link hoặc ảnh vừa đưa vào có đúng đơn đang mở không. Trả {mau, tieu, phu, diem, mo, hoi}; hoi là câu hỏi lại lúc lưu. */
function vdCxSoi(c, name) {
  var s = c.soi; if (!s) return null;
  var la = s.tu === 'ảnh' ? 'cuốc' : 'link', minh = vdCxDon(c, name), ten = function (d) { return [d.khach || d.ma, d.dia_chi].filter(Boolean).join(', '); };
  var don1 = { minh: 1, nhan: 'Đơn đang mở ' + minh.ma, ten: minh.khach, sdt: minh.sdt, dia_chi: minh.dia_chi };
  var diem = s.diem.map(function (p, i) {
    var ds = p.khac ? [] : (p.don || []).map(function (n) { return vdCxDon(c, n); }), d = ds[0] || {};
    return { nhan: (s.tu === 'ảnh' ? 'Ảnh ghi giao tới' : 'Link này giao tới') + (s.diem.length > 1 ? ', điểm ' + (i + 1) : ''), ten: p.ten || d.khach || '', sdt: p.sdt || d.sdt || '', dia_chi: p.dia_chi || d.dia_chi || '',
      khop: ds.length ? 'Khớp đơn ' + vdCxGon(ds.map(function (x) { return x.ma + (x.khach ? ' · ' + x.khach : ''); }), ', ') : p.khac ? '' : 'Chưa khớp đơn nào', la: !ds.length, co: ds.some(function (x) { return x.name === name; }), ro: !!ds.length };
  });
  var kq = { mau: 'xanh', tieu: '', phu: '', diem: diem, mo: 0, hoi: '' }, khac = s.diem.filter(function (p) { return p.khac; })[0], chua = diem.filter(function (x) { return !x.ro; }).length;
  /* Đã thêm đúng đơn đang giữ link vào cuốc này thì link đó là của chung, hết cảnh báo. */
  var trung = (s.trung || []).filter(function (m) { return !c.don.some(function (x) { return vdCxDon(c, x.name).ma === m; }); });
  if (trung.length) {
    Object.assign(kq, { mau: 'do', tieu: 'Link này đang gắn cho đơn ' + vdCxGon(trung, ', '), phu: 'Đi chung cuốc thì bấm Thêm đơn đi chung. Không thì chép lại link của chuyến này.' });
    kq.diem = diem.length ? diem : [don1]; kq.hoi = kq.tieu + ', không phải chỉ của đơn đang mở.';
  } else if (c.lac) {
    Object.assign(kq, { mau: 'do', tieu: 'Nhầm khách: ' + la + ' này không giao tới đơn đang mở', hoi: 'Chuyến này giao cho ' + vdCxGon(c.lac.don.map(function (n) { return ten(vdCxDon(c, n)); }), '; ') + ', không phải đơn đang mở.' });
    kq.diem = diem.concat([don1]);
  } else if (s.nhan) Object.assign(kq, { mau: 'vang', tieu: 'Đã xác nhận xe chở đơn này', phu: 'Địa chỉ trên ' + la + ' không có đơn đang mở.' });
  else if (!s.doc) {
    Object.assign(kq, { mau: 'xam', tieu: 'Máy chưa đọc được link này', phu: 'Mở link xem có đúng giao cho khách này không.', mo: 1, diem: [don1] });
    kq.hoi = c.link && c.link !== c.linkCu ? 'Máy chưa đọc được link này nên không biết xe giao cho ai. Link đúng là chuyến giao cho:\n' + vdCxGon(c.don.map(function (x) { return ten(vdCxDon(c, x.name)); }), '\n') + '?' : '';
  } else if (!diem.length) return null;
  else if (khac) {
    Object.assign(kq, { mau: 'vang', tieu: khac.hoi ? 'Có thể nhầm ' + la + ': địa chỉ khác đơn đang mở' : 'Gần đúng: địa chỉ ghi khác đơn một chút', phu: (khac.gan || []).length ? 'Gần giống đơn ' + vdCxGon(khac.gan.map(function (n) { var d = vdCxDon(c, n); return d.ma + ' · ' + d.khach; }), ', ') + '.' : 'So hai địa chỉ dưới đây.', diem: diem.concat([don1]) });
    if (khac.hoi) kq.hoi = 'Chuyến này ghi giao tới ' + khac.dia_chi + ', khác địa chỉ của đơn: ' + (minh.dia_chi || 'chưa có') + '. Đúng là xe chở đơn này?';
  } else if (!diem.some(function (x) { return x.co; })) {
    Object.assign(kq, { mau: 'vang', tieu: 'Chưa thấy điểm nào của đơn đang mở', diem: diem.concat([don1]) });
    kq.hoi = 'Chuyến này có ' + diem.length + ' điểm giao, chưa thấy điểm nào là đơn đang mở (' + ten(minh) + ').';
  } else kq.tieu = 'Đúng ' + la + ' của đơn này' + (diem.length > 1 ? ', cuốc có ' + diem.length + ' điểm giao' : '') + (chua ? ', còn ' + chua + ' điểm chưa rõ đơn nào' : '');
  if (s.huy) { kq.mau = 'do'; kq.tieu = 'Chuyến này đã huỷ trên app của hãng'; kq.hoi = [kq.tieu + '.', kq.hoi].filter(Boolean).join('\n'); }
  return kq;
}
/* Màn con của scrVdView: ghi cuốc xe đặt ở app của hãng cho đơn này và các đơn đi chung. */
async function scrVdCuoc(name, kenh) {
  var con = vgbManNay(scrVdCuoc), TD = 'Ghi cuốc xe', dl, mang = vdCxMang && vdCxMang.name === name ? vdCxMang : null;
  vdCxVua = null;
  frame(TD, '<div class="emp"><div class="e1">⏳</div></div>');
  try { dl = await api('vagabond.cuoc_ngoai.mo', { name: name }); }
  catch (e) { if (con()) frame(TD, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Chưa đọc được đơn') + '</div></div>'); return; }
  if (!con()) return;
  vdCxMang = null; /* Chỉ bỏ sau khi mở được đơn: mất mạng giữa chừng thì tải lại màn vẫn còn. */
  /* Phiếu đang gõ chỉ giữ lại khi phần 48 vừa điền bản nháp, hoặc vẫn đang theo dõi đúng màn này (vẽ lại, quay về từ màn con).
     Mở mới thì đọc từ máy chủ, phần 48 tự hỏi có mở tiếp bản đang soạn không. */
  var giu = vdCx && vdCx.name === name && vdCx.sua && (vdCx.nhap || (SD.dk && SD.loai === 'cuoc_xe'));
  if (!giu) {
    var cu = dl.cuoc;
    vdCx = { name: name, sua: 0, dau: dl.dau || '', thay: {}, cho: [], anh: cu ? cu.anh.slice() : [], kenh: (!cu && kenh) || dl.kenh || kenh || '', ma: cu ? cu.ma : '', ma_giam: cu ? cu.ma_giam : '', link: cu ? (cu.link || '') : '', linkCu: cu ? (cu.link || '') : '', so: {},
      tra: cu ? cu.tra : (dl.phi_cu || ''), giam: cu ? (cu.giam || '') : '', diem_lay: dl.diem_lay, don: cu ? cu.don.map(function (n) { return { name: n, km: 0 }; }) : [] };
    if (cu) vdCx.don.forEach(function (x) { x.km = (dl.don.filter(function (d) { return d.name === x.name; })[0] || {}).km || 0; });
    if (!vdCx.don.some(function (x) { return x.name === name; })) vdCx.don.unshift({ name: name, km: 0 });
  }
  var c = vdCx; c.dl = dl; c.nhap = 0; c.so = c.so || {};
  /* Đơn đã chọn giữ trạng thái lúc chọn, kể cả khi mở lại bản nháp: máy chủ so với nó để biết có người sửa ở giữa. */
  dl.don.forEach(function (d) { if (!c.thay[d.name] || !c.don.some(function (x) { return x.name === d.name; })) c.thay[d.name] = d.thay; });
  var tc = function (v) { return v === null || v === undefined ? '' : v; };
  var nhan = function (t, id) { return '<label for="' + id + '" style="display:block;font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">' + t + '</label>'; };
  var KHOI = '<div class="card" style="display:block;padding:12px 14px">', oSt = ' style="height:48px;padding:0 12px;font-size:16px"';
  /* Nhận một kết quả đọc link hay ảnh. Chuyến của khách khác thì KHÔNG điền gì, chỉ báo và mời chuyển sang đúng đơn. */
  function nhan1(kq, tu) {
    var lac = (kq.lac || []).length ? { don: kq.lac, cuoc: kq } : null;
    c.so[tu] = { soi: { tu: tu === 'anh' ? 'ảnh' : 'link', doc: 1, diem: kq.diem || [], huy: kq.da_huy ? 1 : 0, trung: [] }, lac: lac, ma: kq.ma || '' };
    if (lac) return false;
    vdCxDien(c, kq);
    return true;
  }
  /* Ngay dưới ô link: cuốc này giao tới đâu, cho ai, đúng đơn đang mở hay không (anh Việt 01/01/2027). */
  function khoiSoi() {
    var ket = vdCxKet(c, name), k = ket.k, lac = ket.lac; if (!k) return '';
    var m = { xanh: ['#079455', '#ecfdf3', '#05603a', '✅'], vang: ['#dc6803', '#fffaeb', '#93370d', '⚠️'], do: ['#d92d20', '#fef3f2', '#912018', '⛔'], xam: ['#98a2b3', '#f9fafb', '#344054', 'ℹ️'] }[k.mau];
    var nguoi = function (x) { return '<div style="overflow-wrap:anywhere">' + [x.ten ? '<b>' + h(x.ten) + '</b>' : '', h(x.sdt || '')].filter(Boolean).join(' · ') + '</div>' + (x.dia_chi ? '<div style="overflow-wrap:anywhere">' + h(x.dia_chi) + '</div>' : ''); };
    /* Hiện một điểm đáng xem nhất (của đơn đang mở nếu có) và đơn đang mở để so; cuốc nhiều điểm thì phần còn lại thu gọn, nằm dưới nút. */
    var diem = k.diem.filter(function (x) { return !x.minh; }), chinh = diem.filter(function (x) { return x.co; })[0] || diem[0];
    var hien = k.diem.filter(function (x) { return x.minh || x === chinh; }), con1 = diem.filter(function (x) { return x !== chinh; });
    var khoiDiem = function (x) { return '<div style="margin-top:8px;padding-top:8px;border-top:1px solid rgba(16,24,40,.12)"><div style="font-size:13.5px;color:#475467">' + h(x.nhan) + '</div>' + nguoi(x) + (x.khop ? '<div style="font-size:13.5px;font-weight:600;color:' + (x.la ? '#93370d' : '#05603a') + '">' + h(x.khop) + '</div>' : '') + '</div>'; };
    return '<div role="' + (k.mau === 'do' ? 'alert' : 'status') + '" data-cxsoi="' + k.mau + '" style="margin:4px 0 12px;padding:12px;border:1.5px solid ' + m[0] + ';border-radius:12px;background:' + m[1] + ';font-size:14.5px;line-height:1.5;color:#1d2939">' +
      '<div style="font-size:15.5px;font-weight:700;color:' + m[2] + '">' + m[3] + ' ' + h(k.tieu) + '</div>' + (k.phu ? '<div style="color:' + m[2] + '">' + h(k.phu) + '</div>' : '') +
      hien.map(khoiDiem).join('') +
      (k.mo && /^https:\/\//i.test(c.link) ? '<a class="btn gh" data-cxmo="1" href="' + h(c.link) + '" target="_blank" rel="noopener noreferrer" style="display:flex;align-items:center;justify-content:center;min-height:44px;margin-top:10px;text-decoration:none">Mở link xem thử</a>' : '') +
      (lac ? '<button type="button" class="btn" data-cxchuyen="1" style="min-height:48px;margin-top:12px">Chuyển sang đơn ' + h(vdCxDon(c, lac.don[0]).ma) + '</button>' +
        '<button type="button" class="btn gh" data-cxvan="1" style="min-height:44px;margin-top:8px">Đúng là xe chở đơn này</button>' : '') +
      (con1.length ? '<details data-cxdiem="' + con1.length + '" style="margin-top:8px"><summary style="min-height:44px;line-height:44px;font-size:14px;font-weight:600;cursor:pointer">Xem ' + con1.length + ' điểm giao còn lại</summary>' + con1.map(khoiDiem).join('') + '</details>' : '') + '</div>';
  }
  /* Mang link, ảnh sang đúng đơn rồi bỏ khỏi đơn này: mở lại đơn này không gặp link của khách khác.
     Bản soạn dở của đơn này chỉ bỏ sau khi đơn kia đã có bản soạn dở (phần 48), mất mạng giữa chừng vẫn còn để chuyển lại. */
  function chuyenDon() {
    var ket = vdCxKet(c, name), toi = ket.lac.don[0], cuoc = Object.assign({}, ket.lac.cuoc, { lac: [] });
    /* Bên kia đã đọc ra là của đơn khác đơn đích thì không mang theo. Chưa đọc được thì mang, lúc lưu hỏi lại. */
    var theo = function (k) { var x = c.so[k]; return k === ket.tu || !x || !x.soi.doc || !!x.lac && x.lac.don.indexOf(toi) >= 0; };
    /* Kết luận của từng bên đi theo đúng bên đó, kể cả dấu đã huỷ: sang đơn đích chỉ hết câu nhầm khách. */
    var so = {};
    ['link', 'anh'].forEach(function (k) { if (c.so[k] && theo(k)) so[k] = { soi: c.so[k].soi, lac: null, ma: c.so[k].ma }; });
    /* Link và ảnh cùng một cuốc mà một bên đọc ra nhiều điểm hơn: gộp, bên đủ điểm điền sau cùng, không sót đơn đi chung. */
    var kia = (c.so[ket.tu === 'link' ? 'anh' : 'link'] || {}).lac, them = kia && kia.don.indexOf(toi) >= 0 && (!kia.cuoc.ma || !cuoc.ma || vdCxCungMa(kia.cuoc.ma, cuoc.ma)) ? [kia.cuoc] : [];
    vdCxMang = { name: toi, tu: ket.tu, so: so, ds: [cuoc].concat(them).sort(function (a, b) { return (a.diem || []).length - (b.diem || []).length; }), link: theo('link') ? c.link : '', anh: theo('anh') ? c.anh.slice() : [], cuoc: cuoc, nguon: '' };
    if (SD.dk && SD.loai === 'cuoc_xe') { sdLuuNgay(); vdCxMang.nguon = SD.dk; if (SD.roi && SD.roi.dk === SD.dk) SD.roi = null; sdThoi(); }
    vdCx = null;
    return go(function () { return scrVdCuoc(toi, c.kenh); }, true);
  }
  function lay() {
    [['cxLink', 'link'], ['cxMa', 'ma'], ['cxTra', 'tra'], ['cxGiam', 'giam'], ['cxMaGiam', 'ma_giam']].forEach(function (x) { var o = document.getElementById(x[0]); if (o) c[x[1]] = o.value.trim(); });
  }
  /* Chép từng ô để dán sang trang của hãng, khỏi gõ lại. */
  function nutChep(d) {
    /* Đặt xong rồi thì hết cần chép. */
    return !c.ma && !c.link && (d.dia_chi || d.sdt) ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:8px">' + (d.dia_chi ? '<button type="button" class="chip" data-cxchep="dia_chi" data-cxcua="' + h(d.name) + '" style="min-height:44px">Chép địa chỉ</button>' : '') +
      (d.sdt ? '<button type="button" class="chip" data-cxchep="sdt" data-cxcua="' + h(d.name) + '" style="min-height:44px">Chép số điện thoại</button>' : '') + '</div>' : '';
  }
  function dongDon(x) {
    var d = vdCxDon(c, x.name), minh = x.name === name;
    return '<div data-cxdon="' + h(x.name) + '" style="display:block;padding:10px 0;border-top:1px solid #eceff3"><div style="display:flex;flex-direction:row;align-items:center;gap:10px">' +
      '<div style="flex:1;min-width:0;line-height:1.45"><div style="font-size:15px"><b>' + h(d.ma) + '</b> · ' + h(d.khach) + (d.gio ? ' · ' + h(d.gio) : '') + '</div>' +
      '<div style="font-size:13.5px;color:#475467;overflow-wrap:anywhere">' + h(d.dia_chi || 'Chưa có địa chỉ') + (Number(x.km) ? ' · ' + num(x.km) + ' km' : '') + '</div></div>' +
      (minh ? '' : '<button type="button" data-cxbo="' + h(x.name) + '" aria-label="Bỏ đơn ' + h(d.ma) + ' khỏi cuốc" style="flex:none;width:44px;height:44px;border:0;background:transparent;font-size:18px;color:#667085">✕</button>') + '</div>' + (minh ? '' : nutChep(d)) + '</div>';
  }
  function dongCho(p, i) {
    return '<div style="display:block;padding:10px 12px;margin-top:10px;background:#fffaeb;border:1px solid #fedf89;border-radius:12px;font-size:14px;line-height:1.45">' +
      '<b style="color:#93370d">Điểm ' + p.so + ' chưa rõ của đơn nào</b><div style="overflow-wrap:anywhere">' + h([p.ten, p.dia_chi].filter(Boolean).join(' · ') || 'Chưa đọc rõ địa chỉ') + '</div>' +
      '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px"><button type="button" class="btn" data-cxchon="' + i + '" style="flex:1;min-height:44px">Chọn đơn</button>' +
      '<button type="button" class="btn gh" data-cxthoi="' + i + '" style="flex:1;min-height:44px">Không phải đơn mình</button></div></div>';
  }
  function ve() {
    if (!con()) return;
    var deuKm = c.don.length > 1 && c.don.every(function (x) { return Number(x.km) > 0; });
    var chinh = vdCxDon(c, name);
    var html = KHOI + '<div style="font-size:15px;margin-bottom:4px"><b>' + h(chinh.ma) + '</b>' + (chinh.khach ? ' · ' + h(chinh.khach) : '') + '</div>' + nutChep(chinh) +
      (VD_WEB_HANG[c.kenh] ? '<a class="btn' + (c.link || c.ma ? ' gh' : '') + '" data-cxweb="1" href="' + VD_WEB_HANG[c.kenh] + '" target="_blank" rel="noopener noreferrer" style="display:flex;align-items:center;justify-content:center;min-height:48px;margin-top:10px;text-decoration:none">Mở trang đặt xe ' + h(c.kenh) + '</a>' : '') +
      nhan('Link chia sẻ chuyến xe', 'cxLink') + '<input class="nt" id="cxLink" data-khong-ngan="link chuyến xe" type="text" inputmode="url" autocomplete="off" autocapitalize="off" placeholder="Bấm Chia sẻ trên app của hãng rồi dán" value="' + h(c.link) + '"' + oSt + '>' +
      '<button type="button" class="btn gh" data-cxdan="1" style="min-height:44px;margin-top:8px">Dán link vừa chép</button>' +
      '<div style="font-size:13.5px;line-height:1.45;color:' + (c.linkLa ? '#93370d' : '#475467') + ';margin:6px 0 12px">' + (c.linkLa || 'Khách mở link đơn của mình sẽ thấy nút Theo dõi tài xế.') + '</div>' + khoiSoi() +
      '<div style="font-size:14px;line-height:1.5;color:#475467">' + (c.anh.length ? '' : c.tuLink ? 'Link đã có mã cuốc và cước, không cần chụp màn hình.' : 'Đặt xe trên app của hãng, chụp màn hình cuốc xe rồi đưa vào đây. Hệ thống tự đọc mã cuốc, cước, mã giảm giá và các điểm giao.') + '</div>' +
      (c.anh.length ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:12px;padding:6px 0 2px">' + c.anh.map(function (u, i) { return oTep({ url: u, ten: 'Ảnh cuốc xe', anh: 1, co: 84, mo: 'data-cxxem="' + h(u) + '"', go: 'data-cxgo="' + i + '"' }); }).join('') + '</div>' : '') +
      (c.anh.length < 3 ? '<button type="button" class="btn' + (c.anh.length || c.tuLink ? ' gh' : '') + '" data-cxchup="1" style="min-height:48px;margin-top:10px">📷 ' + (c.anh.length ? 'Thêm ảnh của cùng cuốc này' : 'Chụp hoặc chọn ảnh cuốc xe') + '</button>' : '') +
      (c.loi ? '<div role="status" style="margin-top:10px;font-size:14px;line-height:1.5;color:#93370d">' + h(c.loi) + '</div><button type="button" class="btn gh" data-cxdoc="1" style="min-height:44px;margin-top:8px">Đọc lại ảnh</button>' : '') +
      (c.doc ? '<div role="status" style="margin-top:10px;font-size:14px;line-height:1.5;color:#05603a">✓ ' + h(c.doc) + '</div>' : '') +
      (c.huy ? '<div style="margin-top:8px;font-size:14px;line-height:1.5;color:#b42318"><b>Cuốc này đã huỷ.</b> Kiểm lại trước khi lưu.</div>' : '') + '</div>';
    html += '<div class="sec">Cuốc xe</div>' + KHOI +
      '<div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:6px">Hãng xe</div><div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' +
      ['GreenSM', 'BE', 'Grab', 'Ahamove', 'Lalamove'].map(function (t) { return '<button type="button" class="chip' + (c.kenh === t ? ' on' : '') + '" aria-pressed="' + (c.kenh === t) + '" data-cxhang="' + t + '" style="min-height:44px">' + t + '</button>'; }).join('') + '</div>' +
      nhan('Mã cuốc', 'cxMa') + '<input class="nt" id="cxMa" data-khong-ngan="mã cuốc xe" autocapitalize="characters" autocomplete="off" placeholder="Mã chuyến trên app của hãng" value="' + h(c.ma) + '"' + oSt + '>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div style="min-width:0">' + nhan('Cước thực trả (đ)', 'cxTra') + '<input class="nt" id="cxTra" data-oso="tien" min="0" inputmode="numeric" placeholder="Sau khi giảm" value="' + h(tc(c.tra)) + '"' + oSt + '></div>' +
      '<div style="min-width:0">' + nhan('Được giảm (đ)', 'cxGiam') + '<input class="nt" id="cxGiam" data-oso="tien" min="0" inputmode="numeric" placeholder="Nếu có" value="' + h(tc(c.giam)) + '"' + oSt + '></div></div>' +
      nhan('Mã giảm giá', 'cxMaGiam') + '<input class="nt" id="cxMaGiam" data-khong-ngan="mã giảm giá" autocomplete="off" placeholder="Nếu có" value="' + h(c.ma_giam) + '"' + oSt + '>' +
      vdCxDiem(dl.diem, c.diem_lay) + '</div>';
    html += '<div class="sec">Đơn đi cuốc này (' + c.don.length + ')</div>' + KHOI +
      (c.don.length > 1 ? '<div style="font-size:14px;line-height:1.5;color:#475467;padding-bottom:8px">Cước tự chia ' + (deuKm ? 'theo số km từng chặng' : 'đều') + ' cho ' + c.don.length + ' đơn, cộng lại đúng bằng cước thực trả.</div>' : '') +
      c.don.map(dongDon).join('') + c.cho.map(dongCho).join('') +
      '<button type="button" class="btn gh" data-cxthem="1" style="min-height:44px;margin-top:10px">+ Thêm đơn đi chung</button></div>';
    if (c.kenh === 'GreenSM' && !dl.cuoc && !dl.goi_tu_app && isSales()) html += '<button type="button" class="btn gh" data-cxgoi="1" style="min-height:44px">Gọi từ đây, không áp mã giảm giá</button>';
    var b = frame(TD, html, { dangDo: function () { return !!c.sua && vdCx === c; }, footer: '<button type="button" class="btn" id="cxLuu">Lưu cuốc xe</button>' });
    b.addEventListener('input', function () { c.sua = 1; lay(); });
    document.getElementById('cxLink').onchange = function () { return docLink(); };
    b.addEventListener('click', bam);
    document.getElementById('cxLuu').onclick = luu;
  }
  function chonDon(tieuDe, dau, xong) {
    var da = c.don.map(function (x) { return x.name; });
    var ds = dl.don.filter(function (d) { return da.indexOf(d.name) < 0 && !d.khoa; });
    if (!ds.length) return baoTin('Không còn đơn nào khác giao trong ngày này.');
    ds = ds.filter(function (d) { return dau.indexOf(d.name) >= 0; }).concat(ds.filter(function (d) { return dau.indexOf(d.name) < 0; }));
    sheet(tieuDe, ds.map(function (d) { return { value: d.name, label: d.ma + ' · ' + d.khach, phu: [d.gio, d.dia_chi, d.ai].filter(Boolean).join(' · '), tim: d.dia_chi }; }), null, function (o) { c.sua = 1; xong(o.value); ve(); }, 'tim');
  }
  /* Link của GreenSM, Be cho đọc luôn mã cuốc, cước, các điểm giao. Mã giảm giá thì link không có, nhắc gõ thêm. */
  function nhanCuoc(kq) {
    if (!kq) { c.so.link = { soi: { tu: 'link', doc: 0, diem: [], trung: [] } }; return; }
    if (!nhan1(kq, 'link')) return;
    c.tuLink = c.ma && c.tra !== '' && c.tra !== null ? 1 : 0;
    c.doc = 'Đã đọc link' + (kq.tra !== null ? ': cước ' + money(kq.tra) + ' đ' : '') + (c.sodiem > 1 ? ', ' + c.sodiem + ' điểm giao' : '') + '. Có mã giảm giá thì gõ thêm, xem lại rồi bấm Lưu.';
  }
  /* Dán cả câu chia sẻ cũng được: máy chủ tách link, nhận ra hãng và mã nếu câu có ghi. Ô đã gõ thì giữ. */
  async function docLink(khay) {
    lay();
    /* Câu chia sẻ có thể nhiều dòng, ô một dòng tự bỏ xuống dòng: gọn lại trước để so được với ô. */
    if (khay) { c.link = khay.replace(/\s+/g, ' ').trim().slice(0, 3000); document.getElementById('cxLink').value = c.link; }
    var chu = c.link;
    c.linkLa = '';
    c.so.link = null;
    if (!chu) return ve();
    c.doc = ''; c.tuLink = 0;
    busy(true);
    try {
      var kq = await api('vagabond.cuoc_ngoai.doc_link', { chu: chu, name: name });
      if (!con()) return;
      lay();
      if (c.link !== chu) return;
      if (!kq.link) c.linkLa = 'Chưa nhận ra link. Vào app của hãng bấm Chia sẻ rồi dán lại.';
      else {
        c.link = kq.link;
        if (kq.hang) c.kenh = kq.hang; else c.linkLa = 'Link này không phải tên miền quen của hãng xe. Kiểm lại trước khi lưu vì khách sẽ thấy.';
        if (kq.ma && !c.ma) c.ma = kq.ma;
        /* Be: link đọc được từ v1371. GreenSM xoá link khi chuyến xong (thử link thật 01/01/2027): nói rõ để nhân viên chụp màn hình, không dán đi dán lại. */
        if ((kq.hang === 'GreenSM' || kq.hang === 'BE') && !kq.cuoc) c.linkLa = 'Chưa đọc được chuyến này. Link ' + (kq.hang === 'BE' ? 'Be' : 'GreenSM') + ' chỉ xem được khi xe đang chạy, chuyến xong rồi thì chụp màn hình cuốc xe.';
        if (!(kq.trung || []).length) nhanCuoc(kq.cuoc);
        else c.so.link = { soi: { tu: 'link', doc: kq.cuoc ? 1 : 0, diem: (kq.cuoc || {}).diem || [], trung: kq.trung, huy: (kq.cuoc || {}).da_huy ? 1 : 0 }, ma: (kq.cuoc || {}).ma || '' };
      }
    } catch (e) { c.linkLa = errMsg(e) || 'Chưa kiểm được link.'; }
    finally { busy(false); }
    ve();
  }
  /* Bấm nút thì trình duyệt mới cho đọc khay nhớ. Chỉ lấy khi có link, không đưa chữ khác đang chép vào phiếu. */
  async function dan() {
    var chu = '';
    try { chu = String(await vdCxDocKhay() || ''); }
    catch (e) { return baoTin('Trình duyệt chưa cho đọc phần vừa chép. Giữ vào ô link rồi chọn Dán.'); }
    if (!con()) return;
    if (!/https:\/\//i.test(chu)) return baoTin('Phần vừa chép không có link. Trên trang hoặc app của hãng, bấm Chia sẻ rồi Sao chép.');
    c.sua = 1;
    return docLink(chu);
  }
  /* Quay lại từ trang của hãng: tự lấy link vừa chép. Chỉ nhận link MỚI so với lúc rời đi, đúng tên miền của hãng đang chọn,
     chưa gắn cho đơn nào, và chỉ khi ô link còn trống. Không chắc thì để người bấm nút Dán. */
  async function tuLay() {
    if (!con() || vdCx !== c || !c.doiLink || c.link || c.dangLay) return;
    c.dangLay = 1;
    try {
      if (!await vdCxDuocDoc()) return;
      var chu = String(await vdCxDocKhay() || '');
      if (!/https:\/\//i.test(chu) || chu === c.doiLink.cu) return;
      var kq = await api('vagabond.cuoc_ngoai.doc_link', { chu: chu, name: name });
      if (!con() || vdCx !== c) return;
      lay();
      if (c.link || !kq.link || kq.hang !== c.doiLink.hang || (kq.trung || []).length || ((kq.cuoc || {}).lac || []).length) return;
      c.link = kq.link; c.linkLa = ''; c.sua = 1; c.doiLink = null;
      if (kq.ma && !c.ma) c.ma = kq.ma;
      nhanCuoc(kq.cuoc);
      ve(); toast('Đã lấy link chuyến xe vừa chép');
    } catch (e) { /* Không đọc được thì còn nút Dán. */ }
    finally { c.dangLay = 0; }
  }
  async function roiDi() {
    var doi = c.doiLink = { hang: c.kenh, cu: null };
    try { if (await vdCxDuocDoc()) doi.cu = String(await vdCxDocKhay() || ''); } catch (e) { /* Khay trống. */ }
  }
  async function doc() {
    busy(true); c.loi = ''; c.doc = '';
    try {
      var kq = await api('vagabond.cuoc_ngoai.doc', { name: name, anh: JSON.stringify(c.anh) });
      if (nhan1(kq, 'anh')) c.doc = 'Đã đọc ảnh' + (c.sodiem > 1 ? ', cuốc có ' + c.sodiem + ' điểm giao' : '') + '. Xem lại rồi bấm Lưu.' + (c.ma ? '' : ' Ảnh không có mã cuốc, vui lòng gõ thêm.');
    } catch (e) { c.loi = errMsg(e) || 'Chưa đọc được ảnh, vui lòng gõ tay.'; }
    busy(false); ve();
  }
  function bam(e) {
    var t = function (k) { var x = e.target.closest('[data-' + k + ']'); return x ? x.getAttribute('data-' + k) : null; }, v;
    if ((v = t('cxgo')) !== null) { e.stopPropagation(); c.anh.splice(+v, 1); c.sua = 1; 
      /* Hết ảnh thì bỏ kết luận của ảnh, kết luận của link còn nguyên. Còn ảnh mà đang bị nghi nhầm thì đọc lại phần còn lại. */
      if (!c.anh.length) c.so.anh = null;
      else if (c.so.anh && (vdCxSoi(Object.assign({}, c, { soi: c.so.anh.soi, lac: c.so.anh.lac }), name) || {}).hoi) return doc();
      return ve();
    }
    if ((v = t('cxxem'))) return rndXemAnh(v);
    if (t('cxweb')) { roiDi(); return; }
    if (t('cxdan')) return dan();
    if (t('cxchuyen')) return chuyenDon();
    if (t('cxvan')) {
      var k0 = vdCxKet(c, name).lac; c.sua = 1;
      ['link', 'anh'].forEach(function (k) { var x = c.so[k]; if (x && x.lac && x.lac.don.join() === k0.don.join()) { x.lac = null; x.soi.nhan = 1; } });
      vdCxDien(c, k0.cuoc); return ve();
    }
    if ((v = t('cxchep'))) {
      var cua = vdCxDon(c, e.target.closest('[data-cxchep]').getAttribute('data-cxcua'));
      return navigator.clipboard.writeText(String(cua[v] || '')).then(function () { toast(v === 'sdt' ? 'Đã chép số điện thoại' : 'Đã chép địa chỉ'); }, function () { baoTin('Chưa chép được: ' + cua[v]); });
    }
    if ((v = t('cxhang'))) { c.kenh = v; c.sua = 1; return ve(); }
    if ((v = t('gxlay'))) { c.diem_lay = v; c.sua = 1; return ve(); }
    if ((v = t('cxbo'))) { c.don = c.don.filter(function (x) { return x.name !== v; }); c.sua = 1; return ve(); }
    if (t('cxdoc')) return doc();
    if (t('cxthem')) return chonDon('Chọn đơn đi chung cuốc', [], function (n) { c.don.push({ name: n, km: 0 }); });
    if ((v = t('cxchon')) !== null) { var p = c.cho[+v]; return chonDon('Điểm ' + p.so + ' là đơn nào', p.gan, function (n) { c.don.push({ name: n, km: Number(p.km) || 0 }); c.cho.splice(+v, 1); }); }
    if ((v = t('cxthoi')) !== null) { c.cho.splice(+v, 1); c.sua = 1; return ve(); }
    if (t('cxgoi')) { vdCx = null; return go(function () { return scrVdGoiXe(name, 'GreenSM'); }, true); }
    if (t('cxchup')) return vdChupAnh(async function (blob) {
      try { c.anh.push(await vdUpload(blob, 'Van Don', name, 'anh_cuoc')); c.sua = 1; }
      catch (er) { busy(false); return baoTin(errMsg(er) || 'Chưa tải được ảnh lên'); }
      return doc();
    }, '', 2200);
  }
  async function luu() {
    lay();
    if (!c.kenh) return baoTin('Chọn hãng xe trước khi lưu.');
    var thieu = [];
    if (!c.ma) thieu.push('Chưa có mã cuốc.');
    if (c.tra === '' || c.tra === null) thieu.push('Chưa có cước thực trả.');
    if (c.cho.length) thieu.push('Còn ' + c.cho.length + ' điểm giao chưa chọn đơn.');
    /* Gom mọi điều cần nhắc vào MỘT hộp hỏi. Link máy không đọc được thì chỉ người biết xe giao cho ai. */
    var ket = vdCxKet(c, name), nhac = ket.hoi.slice(), soi = ket.k;
    if (thieu.length) nhac.push(thieu.join('\n') + '\nThiếu thì sao kê của hãng về khó khớp, bổ sung sau được.');
    if (nhac.length && !await confirmSheet('Kiểm lại trước khi lưu', nhac.join('\n\n'), (soi && soi.mau === 'do') || thieu.length ? 'Vẫn lưu' : 'Đúng, lưu')) return;
    var thay = {}, dongY = [];
    c.don.forEach(function (x) { if (c.thay[x.name]) thay[x.name] = c.thay[x.name]; });
    busy(true);
    try {
      for (;;) {
        var kq = await vdGoiThay('vagabond.cuoc_ngoai.luu', { name: name, du: JSON.stringify({ dau: c.dau, kenh: c.kenh, ma: c.ma, ma_giam: c.ma_giam, link: c.link, tra: c.tra, giam: c.giam, diem_lay: c.diem_lay, anh: c.anh, don: c.don, cuoc_moi: c.moi, dong_y: dongY }) }, thay);
        if (!kq) { toast('Chưa ghi gì.'); return; }
        if (!kq.hoi) break;
        busy(false);
        if (!await confirmSheet('Kiểm lại cuốc xe', kq.hoi.map(function (x) { return x.cau; }).join('\n\n'), 'Đồng ý, lưu')) return;
        busy(true);
        dongY = dongY.concat(kq.hoi.map(function (x) { return x.k; }));
      }
      if (vdCx === c) vdCx = null;
      toast(kq.so_don > 1 ? 'Đã ghi cuốc ' + c.kenh + ' cho ' + kq.so_don + ' đơn: ' + kq.don.map(function (x) { return x.ma + ' ' + money(x.phi) + ' đ'; }).join(', ') : 'Đã ghi cuốc ' + c.kenh, kq.so_don > 1 ? 7000 : undefined);
      if (con()) go(function () { return scrVdView(name); }, true);
    } catch (e) { baoTin(errMsg(e) || 'Chưa lưu được cuốc xe'); }
    finally { busy(false); }
  }
  if (mang && !giu) {
    var cung = dl.cuoc && vdCxCungMa(dl.cuoc.ma, mang.cuoc.ma);
    /* Cùng một cuốc đã ghi thì bổ sung, không bỏ link và ảnh đang có. */
    c.link = mang.link || (cung ? c.link : ''); c.anh = (cung ? c.anh.filter(function (u) { return mang.anh.indexOf(u) < 0; }) : []).concat(mang.anh).slice(-3); c.sua = 1; vdCxVua = { nguon: mang.nguon };
    /* Đơn này đã có cuốc KHÁC: bắt đầu phiếu trống, không lẫn mã giảm giá, cước, đơn đi chung của cuốc cũ. Đơn đi chung vẫn ở cuốc cũ. */
    if (dl.cuoc && !cung) {
      Object.assign(c, { moi: 1, ma: '', ma_giam: '', tra: '', giam: '', don: [{ name: name, km: 0 }], cho: [], diemDoc: null });
      c.linkLa = 'Đơn này đã ghi cuốc ' + h(dl.cuoc.ma || 'chưa có mã') + '. Bấm Lưu là thay bằng cuốc vừa chuyển sang' + (dl.cuoc.don.length > 1 ? ', các đơn đi chung vẫn ở cuốc cũ.' : '.');
    }
    c.so = mang.so; mang.ds.forEach(function (k) { vdCxDien(c, k); });
    c.tuLink = mang.tu === 'link' && c.ma && c.tra !== '' && c.tra !== null ? 1 : 0;
    c.doc = 'Đã chuyển sang đúng đơn. Xem lại rồi bấm Lưu.';
  }
  ve();
  vdCxVe = tuLay;
  if (!vdCxNghe && typeof window !== 'undefined') { vdCxNghe = 1; window.addEventListener('focus', function () { if (vdCxVe) vdCxVe(); }); }
}
/* Mot o, hai viec khac nhau: AI CHO hop banh, va KHACH LAY O DAU.
   Chon diem KHONG go ten shipper ra, vi don hay gap nhat la banh lam o 307
   roi book xe cho ra 9TCV cho khach den lay (anh Viet 05/09/2026). Muon bo
   diem thi co dong rieng, chi hien khi don dang co diem.
   Khách hẹn tự lấy (anh Việt 28/12/2026): điểm khách hẹn đứng đầu, kèm lối đổi sang giao tận nơi. */
/* Mã đơn trong sổ đơn ERP: VGB..., hay dãy số của đơn lên từ trước 27/12/2026 (v1350, sổ đơn giữ nguyên số). */
function vdDonVgb(d) {
  return [d && d.ma_don, d && d.pancake_id].map(function (x) { return String(x || '').trim().toUpperCase(); })
    .filter(function (x) { return /^(VGB\d{4}E\d+|\d{5,7})$/.test(x); })[0] || '';
}
/* THUẦN: khách hẹn tự lấy theo ĐƠN. Vận đơn cũ chưa ghi cách nhận thì đọc theo kênh, như máy chủ. */
function vdHenLay(d) {
  if (!d) return false;
  if (d.hen_lay !== undefined) return !!Number(d.hen_lay);
  return d.cach_nhan ? d.cach_nhan === 'Tự lấy' : d.kenh === 'Khách tự lấy';
}
function vdOpsGiao(ds, d) {
  /* Chỉ mời gỡ khi đơn đang có người chở; dòng không có số liệu thì vẫn để. */
  var out = !d || !d.name || d.shipper || vdApp(d.kenh) ? [{ value: '', label: 'Gỡ người chở, giữ nguyên nơi khách lấy', icon: '↩️' }] : [];
  if (d && d.diem_pickup) {
    out.push(vdHenLay(d) ? { value: 'bodiem', label: 'Bỏ điểm lấy, để phân công lại', icon: '↩️', phu: 'Đơn về ô Cần phân công, cách nhận giữ nguyên' }
      : { value: 'bodiem', label: 'Bỏ điểm, quay lại giao tận nơi cho khách', icon: '🏠' });
  }
  var hen = vdHenLay(d), diem = (vtDiem || []).map(function (x) {
    var dung = hen && x.ma === d.diem_hen;
    return { value: 'diem:' + x.ma, label: 'Khách tự lấy tại ' + x.ngan, icon: '🏬', tim: x.nhan, dung: dung,
      phu: dung ? 'Điểm khách đã hẹn' : hen ? '' : d && d.name && !d.diem_pickup && vdDonVgb(d) ? 'Khách đổi ý tự ra lấy: hệ thống bỏ phí giao, tính tiền trả lại' : '' };
  });
  if (hen) {
    diem.sort(function (a, b) { return (b.dung ? 1 : 0) - (a.dung ? 1 : 0); });
    return diem.concat([{ value: 'doigiao', label: 'Khách đổi ý, cần giao tận nơi', icon: '🏠',
      phu: 'Điền địa chỉ, hệ thống tính phí giao thu thêm' }], out, vdOpsCho(ds));
  }
  return out.concat((ds || []).map(vdOpNguoi), diem, vdOpsHang());
}
/* THUẦN: đưa gợi ý của hệ thống lên đầu bảng, kèm lý do, không lặp ở dưới. Gợi ý không còn trong danh sách thì bỏ. */
function vdDuaGoiY(ops, goiY) {
  var dau = (goiY || []).map(function (g) {
    var o = ops.filter(function (x) { return x.value === g.v; })[0];
    return o ? Object.assign({}, o, { phu: '💡 Gợi ý: ' + g.vi }) : null;
  }).filter(Boolean);
  return dau.concat(ops.filter(function (x) { return !dau.some(function (y) { return y.value === x.value; }); }));
}
function vdOpNguoi(x) { return { value: x.user, label: x.ten, icon: '🛵' }; }
function vdOpsHang() {
  return VD_APPS.map(function (a) { return { value: 'app:' + a.ten, label: a.ten, img: vdLogoApp(a), phu: a.ten === 'Ahamove' ? 'Xem cước rồi gọi xe ngay từ đây' : VD_PHU_NGOAI }; });
}
function vdOpsCho(ds) { return (ds || []).map(vdOpNguoi).concat(vdOpsHang()); }
/* d: dòng vận đơn màn đang hiện, để máy chủ biết người bấm đang thấy ai giữ đơn. Trả null khi giữ nguyên. */
/* Bảng chọn trả về lựa chọn. Đóng bảng là thôi, việc dừng ở đó, chưa ghi gì. */
function vdHoiChon(tieuDe, ds, d) {
  return new Promise(function (xong) { sheet(tieuDe, ds, null, function (o) { xong(o.value); }); vdGhiDonNao(d); });
}
/* THUẦN: tiền của đơn sau khi khách đổi sang tự lấy, một dòng cho Sales đọc trước khi bấm. */
function vdCauTuLay(x) {
  var c = x.chenh || {}, giam = (Number(x.tong_cu) || 0) - (Number(x.tong_moi) || 0);
  var dau = giam > 0 ? 'Bỏ phí giao ' + money(giam) + ' đ, tổng còn ' + money(x.tong_moi) + ' đ. ' : 'Tổng đơn giữ nguyên ' + money(x.tong_moi) + ' đ. ';
  return dau + (c.loai === 'tra_du' ? 'Trả lại khách ' + money(c.so) + ' đ.' : c.loai === 'du' ? 'Khách đã trả đủ.' : 'Khách còn phải trả ' + money(c.so) + ' đ.');
}
/* Khách đổi cách nhận ngay ở bước phân công (anh Việt 28/12/2026). Trả null khi người bấm chuyển sang việc khác,
   hoặc các ô ghi kèm lúc phân công. Chỉ nhắc và tính hộ tiền, không chặn: luôn có lối chỉ phân công, giữ nguyên đơn. */
async function vdDoiCachNhan(o, d) {
  var v = o.value || '', ma = vdDonVgb(d);
  if (!d || !d.name) return {};
  if (v === 'doigiao') return vdSangGiao(d);
  if (v.indexOf('diem:') === 0) {
    if (vdHenLay(d) && d.diem_hen && v.slice(5) !== d.diem_hen) return vdDoiNoiLay(d, v.slice(5), ma);
    if (vdHenLay(d) || d.diem_pickup || !ma) return {};
    var x, diem = v.slice(5), noi = vdDiemNgan(diem);
    busy(true);
    try { x = await api('vagabond.sua_don.doi_tu_lay', { ma: ma, diem: diem, xem: 1 }); }
    catch (e) { x = { doi: 1, loi: [errMsg(e)] }; }
    busy(false);
    if (!x.doi) return {};
    var loi = (x.loi || []).join(' ');
    var ds = loi ? [] : [{ value: 'doi', label: 'Khách đổi sang tự lấy', icon: '🏬', phu: vdCauTuLay(x) }];
    ds.push({ value: 'gan', label: loi ? 'Vẫn gắn điểm lấy' : 'Chỉ gắn điểm lấy', icon: '📌', phu: loi ? 'Chưa đổi được đơn: ' + loi : 'Giữ nguyên phí giao và tổng tiền của đơn' });
    if (await vdHoiChon('Khách tự lấy tại ' + noi, ds, d) !== 'doi') return {};
    busy(true);
    try { return { tin: (await api('vagabond.sua_don.doi_tu_lay', { ma: ma, diem: diem, xem: 0, phien_ban: x.phien_ban })).loi_nhan }; }
    finally { busy(false); }
  }
  if (!v || v === 'bodiem' || !vdHenLay(d) || d.diem_pickup) return {};
  /* Khách hẹn tự lấy mà chọn người chở: chở ra điểm lấy, hay khách đã đổi ý. */
  var ra = (vtDiem || []).filter(function (p) { return !d.diem_hen || p.ma === d.diem_hen; });
  var chon = await vdHoiChon('Khách hẹn tự lấy. Chở bánh đi đâu?', ra.map(function (p) {
    return { value: 'diem:' + p.ma, label: 'Chở ra ' + p.ngan, icon: '🏬', phu: 'Khách tới đó lấy' };
  }).concat([{ value: 'doigiao', label: 'Khách đổi ý, cần giao tận nơi', icon: '🏠', phu: 'Điền địa chỉ, hệ thống tính phí giao thu thêm' },
    { value: 'gan', label: 'Chỉ phân công', icon: '📌', phu: 'Giữ nguyên đơn, theo địa chỉ đang ghi' }]), d);
  if (chon === 'doigiao') return vdSangGiao(d);
  return chon === 'gan' ? {} : { diem: chon.slice(5) };
}
/* Lịch sử phân công (Sales xin 01/01/2027): ai hay hệ thống gắn người giao, xe, điểm lấy, lúc nào. Một dòng đếm số, bấm mới mở
   (nguyên tắc 17), đặt dưới các nút. Dùng chung cho chi tiết vận đơn và bảng xem đơn. */
function vdLanGan(ds) {
  if (!(ds || []).length) return '';
  return '<details data-vdlangan style="background:#f8fafc;border:1px solid #eaecf0;border-radius:12px;padding:2px 12px;margin:12px 0 0"><summary style="min-height:44px;display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:14px;cursor:pointer"><span>Lịch sử phân công</span><b style="flex:none">' + (ds.length > 1 ? (ds.length - 1) + ' lần' : 'Chưa phân công') + ' ▾</b></summary>' +
    ds.map(function (x) {
      var l = String(x.luc || '');
      return '<div style="padding:6px 0;font-size:14px;line-height:1.4"><b>' + h(l.slice(11, 16) + ' ' + l.slice(8, 10) + '/' + l.slice(5, 7)) + '</b> ' + h(x.cau) + '<span style="display:block;font-size:13px;color:#475467">' + h(x.ai || 'Hệ thống, theo đơn') + '</span></div>';
    }).join('') + '</details>';
}
/* Chọn cửa hàng khác nơi khách hẹn (đơn hẹn Tân Bình bị gắn District 1, 01/01/2027): hỏi lại một lần, không chặn.
   Khách đổi thật thì đổi luôn trên đơn để thẻ, biên nhận, tin gửi khách cùng ghi một nơi. */
async function vdDoiNoiLay(d, diem, ma) {
  var hen = vdDiemNgan(d.diem_hen), moi = vdDiemNgan(diem);
  var chon = await vdHoiChon('Đơn ghi khách lấy tại ' + hen, [
    { value: 'dung', label: 'Khách lấy tại ' + hen, icon: '🏬', phu: 'Phân công đúng nơi khách hẹn' },
    { value: 'doi', label: 'Khách đổi sang ' + moi, icon: '🔁', phu: ma ? 'Đổi luôn trên đơn, tổng tiền giữ nguyên' : 'Chỉ phân công, nhớ sửa nơi lấy trên đơn gốc' }], d);
  if (chon === 'dung') return { noi: d.diem_hen };
  if (!ma) return {};
  busy(true);
  /* Đơn đã khoá (ghi sổ hoá đơn) thì vẫn phân công được, chỉ nói rõ là đơn chưa đổi. */
  try {
    var x = await api('vagabond.sua_don.doi_tu_lay', { ma: ma, diem: diem, xem: 1 });
    if (!x.doi) return {};
    if ((x.loi || []).length) throw new Error(x.loi.join(' '));
    return { tin: (await api('vagabond.sua_don.doi_tu_lay', { ma: ma, diem: diem, xem: 0, phien_ban: x.phien_ban })).loi_nhan };
  } catch (e) { return { tin: 'Đã phân công tại ' + moi + '. Nơi lấy trên đơn chưa đổi được: ' + errMsg(e) }; }
  finally { busy(false); }
}
/* Mở thẻ Sửa đơn đang có, chọn sẵn Giao tận nơi. */
function vdSangGiao(d) {
  var ma = vdDonVgb(d);
  if (ma) go(function () { return scrTaoDonNgoai(ma, 1); });
  else baoTin('Vận đơn này không gắn với đơn nào trong sổ đơn. Sửa địa chỉ, phí giao ngay trên vận đơn, rồi bấm Phân công giao hàng.', 'Đổi sang giao tận nơi');
  return null;
}
async function vdGanNguoiGiao(name, o, d, them) {
  var v = them && them.noi ? 'diem:' + them.noi : o.value || '';
  var ten = v.indexOf('app:') === 0 ? v.slice(4) : '';
  var gan = function (ts) { return vdGoiThay('vagabond.van_don.gan_shipper', Object.assign({ name: name }, them && them.diem ? { diem: them.diem } : {}, ts), vdThay(d)); };
  if (d && d.chua_tra && v && v !== 'bodiem' && v.indexOf('diem:') !== 0) {
    busy(false);
    if (!await vdHoiChuaTra([d.chua_tra])) return null;
    busy(true);
  }
  if (ten) {
    return await gan({ kenh: ten }) ? { app: ten } : null;
  }
  if (v.indexOf('diem:') === 0) {
    var ma = v.slice(5);
    if (!await gan({ diem: ma })) return null;
    return { app: '', diem: ma };
  }
  if (v === 'bodiem') {
    if (!await gan({ bo_diem: 1 })) return null;
    return { app: '', boDiem: 1 };
  }
  return await gan({ shipper: v }) ? { app: '' } : null;
}
function vdApp(ten) {
  for (var i = 0; i < VD_APPS.length; i++) { if (VD_APPS[i].ten === ten) return VD_APPS[i]; }
  return null;
}
function vdLogoApp(a) {
  // Logo that cua don vi van chuyen (anh Viet gui 03/08), nhung thang vao ma
  // duoi dang data URI cho khoi phu thuoc tep ngoai. GreenSM chua co logo nen
  // van dung khoi chu tam.
  if (a.anh) return a.anh;
  var co = a.nhan.length <= 2 ? 15 : (a.nhan.length <= 3 ? 13 : 11);
  var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 40" width="64" height="40">' +
    '<rect x="0" y="0" width="64" height="40" rx="9" fill="' + a.nen + '"/>' +
    '<text x="32" y="20" fill="' + a.chu + '" font-family="Helvetica,Arial,sans-serif" font-size="' + co +
    '" font-weight="bold" text-anchor="middle" dominant-baseline="central">' + a.nhan + '</text></svg>';
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}
/* dong: dòng vận đơn đang có trong tay. xong: vẽ lại màn đã gọi; bỏ trống là màn Vận đơn. */
async function vdChonShipper(name, dong, xong) {
  xong = xong || function () { go(scrVanDon, true); };
  busy(true);
  if (!vtShipper) { try { vtShipper = await api('vagabond.van_don.ds_shipper'); } catch (e) { vtShipper = []; } }
  await vdNapDiem();
  busy(false);
  /* Lay dong tuong ung tu danh sach dang mo, de biet don nay da gan diem
     chua ma hien dong "Bo diem". Khong doc lai may chu vi danh sach vua
     tai xong dang nam san trong tay. */
  var r0 = dong || (vdDs || []).filter(function (x) { return x.name === name; })[0] || {};
  var ops = vdDuaGoiY(vdOpsGiao(vtShipper, r0), r0.goi_y);
  sheet('Phân công đơn này cho ai', ops, r0.shipper || '-', async function (o) {
    var them;
    try { them = await vdDoiCachNhan(o, r0); }
    catch (e) { return baoTin(errMsg(e), 'Chưa đổi được cách nhận'); }
    if (!them) return;
    busy(true);
    try {
      var kq = await vdGanNguoiGiao(name, o, r0, them);
      busy(false);
      if (!kq) { toast('Giữ nguyên người giao.'); return xong(); }
      if (kq.app) {
        vdMoXe(name, kq.app);
        return;
      }
      toast(them.tin ? them.tin : kq.boDiem ? (vdHenLay(r0) ? 'Đã bỏ điểm lấy. Đơn về Cần phân công.' : 'Đã bỏ điểm. Đơn quay lại giao tận nơi cho khách.')
        : kq.diem
        ? 'Đơn để khách ra ' + vdDiemNgan(kq.diem) + ' lấy. Quầy đó thấy đơn ở ô Khách tự lấy.'
        : (o.value ? 'Đã phân công cho ' + o.label : 'Đã gỡ người chở khỏi đơn'), them.tin ? 8000 : undefined);
      xong();
    } catch (e) { busy(false); baoTin((e && e.message) || 'Phân công lỗi'); }
  }, 'tim');
  vdGhiDonNao(r0);
}

async function vdInPhieu(names) {
  busy(true);
  var ds;
  try { ds = await api('vagabond.van_don.phieu_in', { names: JSON.stringify(names) }); }
  catch (e) { busy(false); baoTin((e && e.message) || 'Không lấy được dữ liệu để in'); return; }
  busy(false);
  if (!ds || !ds.length) { toast('Không có đơn nào để in.'); return; }
  /* Tờ giấy do máy chủ dựng theo khuôn chung (giay_ban_hang.phieu_giao), ở đây chỉ ghép xấp để in. */
  var body = ds.map(function (d, i) { return '<div class="to"' + (i ? ' style="page-break-before:always"' : '') + '>' + d.html + '</div>'; }).join('');
  var doc = '<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8">'
    + '<title>Phiếu giao hàng - The Vagabond Pâtisserie</title>'
    + '<style>body{margin:0}@media screen{.to{width:180mm;margin:12mm auto}}</style></head><body>' + body
    + '<script>window.onload=function(){setTimeout(function(){window.print();},600);};<\/script>'
    + '</body></html>';
  var w = window.open('', '_blank');
  if (!w) { baoTin('Trình duyệt chặn cửa sổ in. Cho phép mở cửa sổ mới rồi bấm In lại.'); return; }
  w.document.open(); w.document.write(doc); w.document.close();
}

/* ---------- Van don: loc theo phuong / khung gio + xep tuyen (03/08/2026) ----------
   Sales truoc day loc tay tren Pancake roi in mot to A4 moi shipper. Khoi nay dua
   the khung gio + phuong ve app, va de xuat thu tu chay cho tung chuyen. ---------- */
var vdPhuong = null, vdTagGio = null, vdBuoi = null, vdBoLoc = null;
var vdKenh = null, vdGio = null;
/* Tab dang dung, tu khoa dang go, kieu sap xep. Giu trong phien nen doi
   ngay hay mo mot don roi quay lai van dung cho cu. */
var vdTab = null, vdTim = '', vdSap = '';
/* VE SUONG: ve lai man bang dung du lieu dang cam, KHONG goi lai may chu.
   Chi dat co nay cho viec DOI CACH NHIN - go o tim, doi tab, doi chip, doi
   kieu sap xep. Moi viec DOI DU LIEU (gan shipper, gop chuyen, dong bo,
   doi soat, doi ngay) deu phai de man tai lai binh thuong.

   Vi sao phai co: o tim ve lai man sau moi 220ms go, ma man nay moi lan ve
   la goi hai lan API danh sach. Go mot ten khach mat muoi nhip la muoi lan
   keo ca ngay don ve - dien thoai dung hinh va may chu an dan vo co. */
var vdDs = null, vdDsNgay = null, vdVeSuong = 0;
var vtBuoiChon = null, vtSoTuyen = 2, vtDiemLay = 'Bếp', vtKq = null, vtShipper = null;

/* Truoc 13/08/2026 cac bo loc day het xuong may chu, nen man hinh chi nhan
   ve phan DA LOC - khong the dem duoc moi nhom con bao nhieu don de ghi len
   chip. Nay keo ca ngay ve mot lan (moi ngay toi da 500 don, khong nang) roi
   loc ngay tren may, chip nao cung mang dung con so cua no. */
function vdThamSo() {
  return { ngay: vdNgay };
}
function vdPhuongNgan(x) {
  var t = String(x || '').replace(/^(Phường|Xã|Thị trấn)\s+/i, '');
  return /^[0-9]+$/.test(t) ? 'P.' + t : t;
}
function vdThe(bg, txt, lop) {
  return '<span' + (lop ? ' class="' + lop + '"' : '') + ' style="display:inline-block;background:' + bg + ';color:#fff;border-radius:6px;padding:1px 6px;font-size:11px;line-height:16px;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere">' + txt + '</span>';
}
/* Mau va icon cua tung trang thai van don, dung chung cho icon dau dong va
   chip mau. Loan Anh 08/08/2026: dau tick xanh nho o dau dong kho nhin, doi
   sang chip co chu. */
var VD_TT_PICKUP = 'Chờ khách lấy';
var VD_TT_ICON = { 'Chờ giao': '📦', 'Chờ khách lấy': '🏬', 'Đang giao': '🛵', 'Đã giao': '✅', 'Không giao được': '⚠️', 'Huỷ': '⛔' };
var VD_TT_MAU = { 'Chờ giao': '#64748b', 'Chờ khách lấy': '#7c3aed', 'Đang giao': '#0369a1', 'Đã giao': '#12a150', 'Không giao được': '#b91c1c', 'Huỷ': '#7f1d1d' };
/* Ba diem pickup nap tu may chu mot lan roi giu lai, giong vtShipper. */
var vtDiem = null;
function vdDiemNgan(ma) {
  var x = (vtDiem || []).filter(function (d) { return d.ma === ma; })[0];
  return x ? x.ngan : (ma || '');
}
function vdDiemDiaChi(ma) {
  var x = (vtDiem || []).filter(function (d) { return d.ma === ma; })[0];
  return x ? (x.dia_chi || '') : '';
}
function vdNhanDiem(ma) {
  var n = vdDiemNgan(ma);
  return n ? 'Pickup tại ' + n : '';
}
async function vdNapDiem() {
  if (vtDiem) return vtDiem;
  try { vtDiem = await api('vagabond.van_don.ds_diem_pickup'); } catch (e) { vtDiem = []; }
  return vtDiem;
}
function vdHuyHieu(r) {
  var t = [];
  var tt = r.trang_thai || '';
  if (tt) t.push(vdThe(VD_TT_MAU[tt] || '#64748b', (VD_TT_ICON[tt] || '') + ' ' + h(tt)));
  /* Hai cho hay sot nhat: don chua ai nhan giao, va tien COD da thu ma chua
     doi soat. */
  if (tt === 'Chờ giao' && !r.shipper) t.push(vdThe('#c2410c', '🛵 Chưa phân công'));
  if (r.diem_pickup) t.push(vdThe('#7c3aed', '🏬 ' + h(vdDiemNgan(r.diem_pickup))));
  if (tt === 'Đã giao' && r.tien_thu_ho && !r.da_doi_soat) t.push(vdThe('#a16207', '💵 COD chưa đối soát'));
  if (r.thu_tu) t.push(vdThe('#0f766e', '#' + r.thu_tu + (r.gio_du_kien ? ' ~' + h(r.gio_du_kien) : '')));
  if (r.goi_truoc) t.push(vdThe('#b45309', '📞 Gọi trước'));
  if (r.chup_truoc) t.push(vdThe('#7c3aed', '📷 Gửi ảnh trước'));
  if (r.tre_khung_gio) t.push(vdThe('#b91c1c', '⚠️ Dễ trễ giờ'));
  /* v708: ghi chú in hiện ĐỦ (anh Việt 02/12: "Ghi chú phải hiện hết. Không cắt"). Bản cũ cắt ở 38 ký tự nên
     mất giờ hẹn, lời chúc ở cuối câu. Chip này được xuống dòng, các chip khác giữ một dòng. */
  if (r.ghi_chu_in) t.push(vdThe('#475569', '📝 ' + h(String(r.ghi_chu_in).replace(/[\r\n]+/g, ' ').trim()), 'vdgc'));
  /* Don dieu chuyen: ba thu shipper phai biet TRUOC khi len xe. */
  if (r.la_dieu_chuyen) {
    t.push(vdThe('#0f766e', '🏭 Điều chuyển' + (r.chung_tu_goc ? ' · ' + h(r.chung_tu_goc) : '')));
    if (r.bao_quan === 'Đông') t.push(vdThe('#1d4ed8', '🧊 Hàng đông' + (r.phut_ngoai_lanh ? ' · tối đa ' + r.phut_ngoai_lanh + ' phút' : '')));
    else if (r.bao_quan === 'Mát') t.push(vdThe('#0891b2', '❄️ Hàng mát' + (r.phut_ngoai_lanh ? ' · tối đa ' + r.phut_ngoai_lanh + ' phút' : '')));
    if (r.so_kien) t.push(vdThe('#7c3aed', '📦 ' + r.so_kien + ' kiện'));
    if (r.tt_chung_tu === 'Đã huỷ') t.push(vdThe('#b91c1c', '⛔ Phiếu gốc đã huỷ'));
  }
  if (!t.length) return '';
  return '<div class="vdtag" style="display:flex;flex-wrap:wrap;gap:4px;margin-top:5px">' + t.join('') + '</div>';
}
/* v617: các bước của một vận đơn cho thanh tiến độ. THUẦN.
   Giao tận nơi: Tạo vận đơn → Phân công → Đang giao → Đã giao.
   Khách tự lấy: Tạo vận đơn → Phân công (gắn điểm lấy) → Chờ khách lấy → Khách đã lấy.
   Không giao được: bước Đang giao đỏ. Huỷ: bước Đã huỷ đỏ. */
function buocVanDon(d) {
  d = d || {};
  var tt = d.trang_thai || 'Chờ giao';
  if (tt === 'Huỷ') return { buoc: [{ ten: 'Tạo vận đơn' }, { ten: 'Đã huỷ', loi: 1 }], hienTai: 1 };
  if (tt === 'Chờ giao' && d.kenh === 'Khách tự lấy' && !d.diem_pickup && !d.shipper) {
    return { buoc: [{ ten: 'Tạo vận đơn' }, { ten: 'Phân công' }, { ten: 'Chờ khách lấy' }, { ten: 'Khách đã lấy' }], hienTai: 1 };
  }
  if (tt === 'Chờ khách lấy' || (d.kenh === 'Khách tự lấy' && tt !== 'Không giao được')) {
    return { buoc: [{ ten: 'Tạo vận đơn' }, { ten: 'Chờ khách lấy' }, { ten: 'Khách đã lấy' }],
      hienTai: tt === 'Đã giao' ? 3 : 1 };
  }
  var buoc = [{ ten: 'Tạo vận đơn' }, { ten: 'Phân công' }, { ten: 'Đang giao' }, { ten: 'Đã giao' }];
  if (tt === 'Đã giao') return { buoc: buoc, hienTai: 4 };
  if (tt === 'Không giao được') { buoc[2] = { ten: 'Không giao được', loi: 1 }; return { buoc: buoc, hienTai: 2 }; }
  if (tt === 'Đang giao' || d.shipper || d.booking_id) return { buoc: buoc, hienTai: 2 };
  return { buoc: buoc, hienTai: 1 };
}
function vdChip(id, nhan, dang) {
  return '<button class="btn gh" id="' + id + '" style="flex:0 0 auto;width:auto;padding:6px 12px;font-size:13px' + (dang ? ';background:#0f766e;color:#fff;border-color:#0f766e' : '') + '">' + nhan + '</button>';
}
/* ================= TAB TRẠNG THÁI màn Vận đơn =================
   Anh Việt 04/09/2026, lấy mẫu màn đơn hàng bên Pancake: *"chia ra các tab
   trạng thái... nguyên lý là tránh rối danh sách, các đơn tự chuyển theo
   trạng thái được gắn để dễ thao tác."*

   VÌ SAO TAB CHỨ KHÔNG THÊM CHIP. Từ 13/08/2026 màn này đã có ba hàng chip,
   trong đó hàng đầu trộn chung hai loại khác hẳn nhau: chip TRẠNG THÁI (chờ
   giao, đã giao, huỷ) và chip DẤU HIỆU cắt ngang mọi trạng thái (có COD,
   thiếu thẻ giờ). Trộn vào một hàng thì người dùng phải tự nhớ cái nào loại
   trừ cái nào. Nay tách hẳn: trạng thái lên TAB, dấu hiệu ở lại hàng chip.

   Một đơn CHỈ nằm trong đúng một tab, nên đổi trạng thái là đơn tự rời tab
   cũ sang tab mới, không phải đi tìm.

   ĐƠN CHỜ GIAO MÀ ĐÃ CÓ SHIPPER NẰM Ở TAB "ĐANG GIAO", không nằm ở "Cần
   phân công". Tab đầu là hàng việc phải làm ngay của Sales; đơn đã giao cho
   ai rồi thì việc phân công đã xong, để lại đó chỉ làm dài thêm hàng chờ.
   Anh Việt chốt sáu tab này 04/09/2026. */
function vdNhomTab() {
  return [
    { k: 'cho_gan', nhan: '🙋 Cần phân công', mau: '#c2410c',
      loc: function (r) { return r.trang_thai === 'Chờ giao' && !r.shipper; } },
    { k: 'pickup', nhan: '🏬 Khách tự lấy', mau: '#7c3aed',
      loc: function (r) { return r.trang_thai === 'Chờ khách lấy' || (!!r.diem_pickup && r.trang_thai !== 'Đã giao' && r.trang_thai !== 'Huỷ'); } },
    { k: 'dang_giao', nhan: '🛵 Đang giao', mau: '#0369a1',
      loc: function (r) { return r.trang_thai === 'Đang giao' || (r.trang_thai === 'Chờ giao' && !!r.shipper); } },
    { k: 'da_giao', nhan: '✅ Đã giao', mau: '#12a150',
      loc: function (r) { return r.trang_thai === 'Đã giao'; } },
    { k: 'hong', nhan: '⚠️ Không giao được', mau: '#b91c1c',
      loc: function (r) { return r.trang_thai === 'Không giao được'; } },
    { k: 'huy', nhan: '⛔ Đã huỷ', mau: '#7f1d1d',
      loc: function (r) { return r.trang_thai === 'Huỷ'; } },
    { k: 'tat_ca', nhan: '📚 Tất cả', mau: '#0f766e',
      loc: function () { return true; } }
  ];
}
/* Khoá lạ thì về "Tất cả" chứ không về tab đầu: thà thấy dư còn hơn tưởng
   là mất đơn. */
function vdTabTim(k) {
  var A = vdNhomTab();
  for (var i = 0; i < A.length; i++) if (A[i].k === k) return A[i];
  return A[A.length - 1];
}
/* Mở màn ra đứng ở tab ĐẦU TIÊN CÒN ĐƠN theo thứ tự việc phải làm. Ngày
   nào cũng mở đúng vào hàng chờ, không phải bấm thêm một nhịp. Shipper thì
   không bao giờ thấy đơn chưa phân công nên bỏ qua tab đó. */
function vdTabMacDinh(ds) {
  var uu = (vdLaShipper() && !isSales()) ? ['dang_giao', 'da_giao'] : ['cho_gan', 'pickup', 'dang_giao', 'da_giao'];
  for (var i = 0; i < uu.length; i++) {
    if (ds.filter(vdTabTim(uu[i]).loc).length) return uu[i];
  }
  return 'tat_ca';
}
/* Tab RỖNG vẫn hiện, khác hẳn chip. Chip rỗng thì ẩn cho gọn, còn tab là bộ
   khung cố định: hôm nay không có đơn huỷ mà tab "Đã huỷ" biến mất thì hôm
   sau nó hiện ra người dùng lại tưởng có gì mới. */
function vdTabHtml(ds) {
  var ra = vdNhomTab().map(function (t) {
    var n = ds.filter(t.loc).length;
    var on = t.k === vdTab;
    return '<button data-vdtab="' + t.k + '" style="flex:0 0 auto;border:0;border-bottom:3px solid ' +
      (on ? t.mau : 'transparent') + ';background:transparent;color:' + (on ? t.mau : (n ? '#4b5563' : '#9ca3af')) +
      ';padding:10px 12px 8px;font-size:13.5px;font-weight:' + (on ? '800' : '600') +
      ';cursor:pointer;white-space:nowrap;font-family:inherit">' + t.nhan +
      ' <span style="background:' + (on ? t.mau : '#e5e7eb') + ';color:' + (on ? '#fff' : '#4b5563') +
      ';border-radius:999px;padding:1px 7px;font-size:11.5px;font-weight:700">' + n + '</span></button>';
  }).join('');
  /* v617: cuon-ngang: hàng tab nằm NGANG và không lộ thanh cuộn (xem .card ở 00-nen.js). */
  return '<div class="card cuon-ngang" data-vdtabs="1" style="padding:0 4px;display:flex;flex-direction:row;gap:2px;overflow-x:auto;-webkit-overflow-scrolling:touch">' + ra + '</div>';
}

/* ---------- Ô tìm nhanh ----------
   Gõ gì cũng ra: mã đơn, tên khách, số điện thoại người đặt hoặc người
   nhận, địa chỉ, phường, tên món, tên chuyến, tên shipper, số phiếu điều
   chuyển gốc. Bỏ dấu và bỏ dấu câu trước khi so (`vgbKhop` ở tệp nền), nên
   gõ "nguyen hue" ra "Nguyễn Huệ" và gõ thiếu dấu cách cũng không hụt.

   Ô tìm CẮT NGANG mọi tab: số trên từng tab được tính lại theo kết quả tìm,
   nên nhìn hàng tab là biết đơn mình tìm đang nằm ở tab nào. */
var VD_TIM_O = ['ma_don', 'name', 'khach', 'sdt', 'nguoi_nhan', 'sdt_nhan',
  'dia_chi', 'dia_chi_lay', 'phuong', 'chuyen', 'kenh', 'booking_id',
  'chung_tu_goc', 'ghi_chu_in', 'the_don', 'mon_tat', 'mon_chinh', 'tag_gio'];
function vdKhoTim(r) {
  var s = [];
  for (var i = 0; i < VD_TIM_O.length; i++) if (r[VD_TIM_O[i]]) s.push(String(r[VD_TIM_O[i]]));
  if (r.shipper) s.push(vdTen(r.shipper));
  return s.join(' ');
}
function vdLocTim(ds) {
  var q = String(vdTim || '').trim();
  if (!q) return ds;
  return ds.filter(function (r) { return vgbKhop(vdKhoTim(r), q); });
}

/* ---------- Sắp xếp danh sách ----------
   Mặc định giữ đúng thứ tự máy chủ trả về, tức thứ tự điểm trong tuyến. Ba
   cách kia là ba việc thật: Sales soát theo khung giờ, kế toán soát tiền
   theo COD, shipper gom theo địa bàn. */
var VD_SAP = [
  { k: '', nhan: '🧭 Theo tuyến' },
  { k: 'gio', nhan: '🕒 Theo khung giờ' },
  { k: 'cod', nhan: '💵 COD lớn trước' },
  { k: 'phuong', nhan: '📍 Theo phường' }
];
function vdSapNhan() {
  for (var i = 0; i < VD_SAP.length; i++) if (VD_SAP[i].k === (vdSap || '')) return !vdSap && vdTab === 'cho_gan' ? '🆕 Mới nhất trước' : VD_SAP[i].nhan;
  return vdTab === 'cho_gan' && !vdSap ? '🆕 Mới nhất trước' : VD_SAP[0].nhan;
}
function vdSapXep(ds) {
  var a = ds.slice();
  var vi = function (x, y) { return String(x || '').localeCompare(String(y || ''), 'vi'); };
  if (vdSap === 'gio') a.sort(function (x, y) { return vi(x.tag_gio || 'zzz', y.tag_gio || 'zzz') || vi(x.gio_giao, y.gio_giao); });
  else if (vdSap === 'cod') a.sort(function (x, y) { return Number(y.tien_thu_ho || 0) - Number(x.tien_thu_ho || 0); });
  else if (vdSap === 'phuong') a.sort(function (x, y) { return vi(x.phuong || 'zzz', y.phuong || 'zzz') || vi(x.tag_gio, y.tag_gio); });
  else if (vdTab === 'cho_gan') a.sort(function (x, y) { return vi(y.creation, x.creation) || vi(y.name, x.name); });
  return a;
}

/* ---------- Hàng chip DẤU HIỆU, cắt ngang mọi trạng thái ----------
   Từ 04/09/2026 hàng này không còn chip trạng thái nào (đã lên tab). Chỉ
   giữ những dấu hiệu mà người dùng cần lọc ra bất kể đơn đang ở bước nào,
   và ba dấu hiệu nguy hiểm về tiền và hàng lạnh thì để lên đầu. */
function vdNhomDau() {
  return [
    { k: '', nhan: '🔎 Không lọc thêm', loc: function () { return true; } },
    { k: '@cod_chua', nhan: '💵 COD chưa đối soát', loc: function (r) { return r.trang_thai === 'Đã giao' && Number(r.tien_thu_ho || 0) > 0 && !r.da_doi_soat; } },
    { k: '@cod', nhan: '💵 Có COD', loc: function (r) { return Number(r.tien_thu_ho || 0) > 0; } },
    { k: '@goc_huy', nhan: '⛔ Phiếu gốc đã huỷ', loc: function (r) { return r.tt_chung_tu === 'Đã huỷ'; } },
    { k: '@tre', nhan: '⚠️ Dễ trễ giờ', loc: function (r) { return !!r.tre_khung_gio; } },
    { k: '@chua_gio', nhan: '🕒 Thiếu thẻ giờ', loc: function (r) { return !(r.tag_gio || '').trim(); } },
    { k: '@goi', nhan: '📞 Gọi trước', loc: function (r) { return !!r.goi_truoc; } },
    { k: '@xn_doi', nhan: '🔁 Khách xin đổi', loc: function (r) { return !!r.xn && r.xn.k === 'xin_doi'; } },
    { k: '@xn_goi', nhan: '📞 Cần gọi khách', loc: function (r) { return vdCanGoi(r.xn); } },
    { k: '@sdt', nhan: '📞 Thiếu số ĐT', loc: function (r) { return !!r.xn && !!(r.xn.thieu_sdt || r.xn.thieu_dat); } },
    { k: '@anh', nhan: '📷 Gửi ảnh trước', loc: function (r) { return !!r.chup_truoc; } },
    { k: '@lanh', nhan: '🧊 Hàng mát, hàng đông', loc: function (r) { return r.bao_quan === 'Mát' || r.bao_quan === 'Đông'; } }
  ];
}
function vdNhomKenh(ds) {
  var out = [{ k: '', nhan: 'Mọi kênh', loc: function () { return true; } }];
  var kenh = [], ship = [];
  ds.forEach(function (r) {
    var a = (r.kenh || '').trim();
    if (a && kenh.indexOf(a) < 0) kenh.push(a);
    var b = (r.shipper || '').trim();
    if (b && ship.indexOf(b) < 0) ship.push(b);
  });
  kenh.sort(function (a, b) { return a.localeCompare(b, 'vi'); });
  ship.sort(function (a, b) { return vdTen(a).localeCompare(vdTen(b), 'vi'); });
  kenh.forEach(function (a) {
    out.push({ k: 'kenh:' + a, nhan: h(a), loc: function (r) { return (r.kenh || '') === a; } });
  });
  /* Chip theo diem pickup: nguoi truc quay 9TCV chi can loc mot cai la ra
     dung phan cua quay minh, khong phai doc het danh sach ca ba diem. */
  var diem = [];
  ds.forEach(function (r) {
    var p = (r.diem_pickup || '').trim();
    if (p && diem.indexOf(p) < 0) diem.push(p);
  });
  diem.sort(function (a, b) { return vdDiemNgan(a).localeCompare(vdDiemNgan(b), 'vi'); });
  diem.forEach(function (p) {
    out.push({ k: 'pk:' + p, nhan: '🏬 ' + h(vdDiemNgan(p)), loc: function (r) { return (r.diem_pickup || '') === p; } });
  });
  ship.forEach(function (b) {
    out.push({ k: 'ship:' + b, nhan: '🛵 ' + h(vdTen(b)), loc: function (r) { return (r.shipper || '') === b; } });
  });
  return out;
}
function vdNhomGio(ds) {
  var out = [{ k: '', nhan: 'Cả ngày', loc: function () { return true; } }];
  var gio = [], phuong = [], chuyen = [];
  ds.forEach(function (r) {
    var a = (r.tag_gio || '').trim();
    if (a && gio.indexOf(a) < 0) gio.push(a);
    var b = (r.phuong || '').trim();
    if (b && phuong.indexOf(b) < 0) phuong.push(b);
    var c = (r.chuyen || '').trim();
    if (c && chuyen.indexOf(c) < 0) chuyen.push(c);
  });
  gio.sort(); phuong.sort(function (a, b) { return a.localeCompare(b, 'vi'); }); chuyen.sort();
  gio.forEach(function (a) {
    out.push({ k: 'gio:' + a, nhan: '🕒 ' + h(a), loc: function (r) { return (r.tag_gio || '') === a; } });
  });
  ['Sáng', 'Chiều', 'Tối'].forEach(function (b) {
    out.push({ k: 'buoi:' + b, nhan: '🌤️ ' + b, loc: function (r) { return (r.buoi || '') === b; } });
  });
  phuong.forEach(function (p) {
    out.push({ k: 'ph:' + p, nhan: '📍 ' + h(vdPhuongNgan(p)), loc: function (r) { return (r.phuong || '') === p; } });
  });
  chuyen.forEach(function (c) {
    out.push({ k: 'ch:' + c, nhan: '🧺 ' + h(c), loc: function (r) { return (r.chuyen || '') === c; } });
  });
  return out;
}
/* Tong theo bo loc: loc cai gi thi phai biet loc ra bao nhieu don, bao
   nhieu tien COD - khong thi phai cong tay tung dong tren man. */
function vdKhoiTong(ds, nhan) {
  var cod = 0, xong = 0, con = 0, codChua = 0;
  ds.forEach(function (r) {
    cod += Number(r.tien_thu_ho || 0);
    if (r.trang_thai === 'Đã giao') {
      xong++;
      /* Tien da thu ma chua ai doi soat: day moi la con so phai di doi
         nguoi, chu tong COD chi noi hom nay ban duoc bao nhieu. */
      if (!r.da_doi_soat) codChua += Number(r.tien_thu_ho || 0);
    } else if (r.trang_thai !== 'Huỷ') con++;
  });
  return '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800;letter-spacing:.3px">TỔNG THEO BỘ LỌC' +
    (nhan ? ' · ' + h(nhan) : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + ds.length + ' vận đơn</span>' +
    '<b style="font-size:19px;color:#0f766e">COD ' + money(cod) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:#6b7280;margin-top:3px">' +
    '<span>Đã giao ' + xong + ' · còn phải giao ' + con + '</span></div>' +
    (codChua ? '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:#a16207;margin-top:2px">' +
      '<span>💵 COD đã thu, chưa đối soát</span><b>' + money(codChua) + ' đ</b></div>' : '') +
    '</div>';
}
function vdChipsHtml(ds) {
  var A = vdNhomDau(), B = vdNhomKenh(ds), C = vdNhomGio(ds);
  if (!locTim(A, vdLoc || '') || locTim(A, vdLoc || '').k !== (vdLoc || '')) vdLoc = null;
  if (!locTim(B, vdKenh || '') || locTim(B, vdKenh || '').k !== (vdKenh || '')) vdKenh = null;
  if (!locTim(C, vdGio || '') || locTim(C, vdGio || '').k !== (vdGio || '')) vdGio = null;
  var fa = locTim(A, vdLoc || '');
  var s = locGonThe([{ ten: 'Trạng thái', tap: vdLoc || '', html: locHang(A, vdLoc || '', 'data-vdla', ds) },
    { ten: 'Kênh', tap: vdKenh || '', html: locHang(B, vdKenh || '', 'data-vdlb', ds.filter(fa.loc)) },
    { ten: 'Khung giờ', tap: vdGio || '', html: locHang(C, vdGio || '', 'data-vdlc', ds.filter(fa.loc)) }], {
    duoi: '<div style="display:flex;gap:7px;flex-wrap:wrap;padding-top:9px">' + posChipNut('data-vdsap="1"', vdSapNhan(), false, false, '#7c3aed') + '</div>', bo: 'vdxoa', boHien: vdCoLoc() });
  if (vdBoLoc && vdBoLoc.so_thieu_the_gio) s += '<div class="sec" style="color:#b45309">⚠️ ' + vdBoLoc.so_thieu_the_gio + ' đơn chưa có thẻ khung giờ. Chọn khung giờ trên đơn rồi bấm Kéo đơn, đơn mới vào được tuyến.</div>';
  return s;
}
/* Co dang loc thu gi khong. Tab khong tinh la loc: tab la cho dung, con loc
   la thu nguoi ta gan them vao va hay quen mat. */
function vdCoLoc() {
  /* Sap xep KHONG tinh la loc: no khong giau don nao di. Nut "Bo het bo
     loc" ma keo luon kieu sap xep ve mac dinh la lam thay doi mot thu
     nguoi ta khong nho la minh vua bo. */
  return !!(vdLoc || vdKenh || vdGio || String(vdTim || '').trim());
}
function vdLocRa(ds) {
  var fa = locTim(vdNhomDau(), vdLoc || '');
  var fb = locTim(vdNhomKenh(ds), vdKenh || '');
  var fc = locTim(vdNhomGio(ds), vdGio || '');
  return ds.filter(function (r) { return fa.loc(r) && fb.loc(r) && fc.loc(r); });
}
function vdNhanLoc(ds) {
  var fa = locTim(vdNhomDau(), vdLoc || '');
  var fb = locTim(vdNhomKenh(ds), vdKenh || '');
  var fc = locTim(vdNhomGio(ds), vdGio || '');
  return [vdTabTim(vdTab).nhan, vdLoc ? fa.nhan : '', vdKenh ? fb.nhan : '', vdGio ? fc.nhan : ''].filter(Boolean).join(' · ');
}
function vdGanChips() {
  var g = function (attr, dat) {
    Array.prototype.forEach.call(document.querySelectorAll('[' + attr + ']'), function (el) {
      el.onclick = function () { dat(el.getAttribute(attr)); vdVeSuong = 1; go(scrVanDon, true); };
    });
  };
  g('data-vdla', function (v) { vdLoc = v || null; });
  g('data-vdlb', function (v) { vdKenh = v || null; });
  g('data-vdlc', function (v) { vdGio = v || null; });
  g('data-vdtab', function (v) { vdTab = v || 'tat_ca'; });
  var bx = document.querySelector('[data-vdxoa]');
  if (bx) bx.onclick = function () { vdLoc = null; vdKenh = null; vdGio = null; vdTim = ''; vdVeSuong = 1; go(scrVanDon, true); };
  var bs = document.querySelector('[data-vdsap]');
  if (bs) bs.onclick = function () {
    sheet('Sắp xếp danh sách theo', VD_SAP.map(function (x) { return { value: x.k, label: x.nhan }; }), vdSap || '', function (o) { vdSap = o.value || ''; vdVeSuong = 1; go(scrVanDon, true); });
  };
}
async function vdChiDuongToi() {
  busy(true);
  try {
    var ds = await api('vagabond.van_don.chuyen_cua_toi', { ngay: vdNgay });
    busy(false);
    var co = (ds || []).filter(function (x) { return x.link_chi_duong; });
    if (!co.length) { toast('Chưa có đơn nào còn phải giao trong chuyến của mình.'); return; }
    if (co.length === 1) { window.open(co[0].link_chi_duong, '_blank'); return; }
    sheet('Mở chỉ đường chuyến nào?', co.map(function (x) { return { value: x.link_chi_duong, label: x.chuyen + ' · còn ' + x.con_lai + ' đơn', icon: '🗺️' }; }), '', function (o) { window.open(o.value, '_blank'); });
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không tải được chuyến'); }
}

async function scrVdTuyen() {
  if (!vdNgay) vdNgay = today();
  var html = '<div class="card" style="padding:12px 14px">'
    + '<div class="sec" style="margin:0 0 8px;padding:0">Xếp tuyến ngày ' + h(vdNgay) + ' · chỉ lấy đơn nội bộ đang chờ giao, chưa gán ai</div>'
    + '<div style="display:flex;gap:8px;flex-wrap:wrap">'
    + '<button class="btn gh" id="vtB" style="flex:1;min-width:110px">🌤️ ' + h(vtBuoiChon || 'Cả ngày') + '</button>'
    + '<button class="btn gh" id="vtS" style="flex:1;min-width:110px">🛵 ' + vtSoTuyen + ' shipper</button>'
    + '<button class="btn gh" id="vtL" style="flex:1;min-width:110px">🏠 ' + h(vtDiemLay) + '</button>'
    + '</div>'
    + '<button class="btn" id="vtChay" style="margin-top:10px;width:100%">🧭 Đề xuất tuyến</button>'
    + '</div>';
  if (vtKq) {
    if (vtKq.thong_bao) html += '<div class="sec">' + h(vtKq.thong_bao) + '</div>';
    (vtKq.bo_qua || []).length && (html += '<div class="sec" style="color:#b45309">⚠️ ' + vtKq.bo_qua.length + ' đơn không xếp được vì chưa ra toạ độ: ' + h(vtKq.bo_qua.map(function (x) { return x.ma_don; }).join(', ')) + '</div>');
    (vtKq.tuyen || []).forEach(function (t, ix) {
      html += '<div class="sec">Tuyến ' + t.tuyen + ' · ' + t.so_don + ' đơn · ' + t.tong_km + ' km · ' + h(t.bat_dau) + ' đến ' + h(t.ket_thuc) + (t.tong_cod ? ' · COD ' + money(t.tong_cod) : '') + (t.phut_tre ? ' · ⚠️ trễ ' + t.phut_tre + ' phút' : '') + '</div>';
      html += '<div class="card">';
      t.diem.forEach(function (d) {
        html += '<div class="' + vdNhay(d.xn).trim() + '" style="display:flex;gap:10px;padding:10px 14px;border-bottom:1px solid #f0f0f0">'
          + '<div style="flex:1;min-width:0">'
          + '<div class="h1">#' + d.thu_tu + ' · ' + h(d.ma_don || '') + ' · ' + h(d.khach || '') + '</div>'
          + '<div class="h2">' + (d.gio_du_kien ? 'đến ~' + h(d.gio_du_kien) + ' · ' : '') + (d.tag_gio ? h(d.tag_gio) + ' · ' : '') + h(vdPhuongNgan(d.phuong || '')) + ' · ' + d.km_chang + ' km</div>'
          + '<div class="h2">' + h((d.dia_chi || '').slice(0, 70)) + '</div>'
          + vdChipXn(d.xn, 1) + vdHuyHieu({ goi_truoc: d.goi_truoc, chup_truoc: d.chup_truoc, tre_khung_gio: d.tre, ghi_chu_in: d.ghi_chu_in })
          + '</div>'
          + (d.tien_thu_ho ? '<b style="white-space:nowrap;font-size:13px">' + money(d.tien_thu_ho) + '</b>' : '')
          + '</div>';
      });
      html += '</div>';
      html += '<div style="display:flex;gap:8px;padding:0 14px 16px">'
        + '<button class="btn" data-chot="' + ix + '" style="flex:2">✅ Giao tuyến này</button>'
        + '<button class="btn gh" data-map="' + ix + '" style="flex:1">🗺️ Chỉ đường</button>'
        + '</div>';
    });
  }
  frame('Xếp tuyến', html);
  var g = function (id, fn) { var b = document.getElementById(id); if (b) b.onclick = fn; };
  g('vtB', function () {
    sheet('Xếp cho buổi nào', [
      { value: '', label: 'Cả ngày', icon: '🗓️' },
      { value: 'Sáng', label: 'Sáng (7h - 12h)', icon: '🌅' },
      { value: 'Chiều', label: 'Chiều (12h - 17h)', icon: '☀️' },
      { value: 'Tối', label: 'Tối (17h - 22h)', icon: '🌙' }
    ], vtBuoiChon || '', function (o) { vtBuoiChon = o.value || null; vtKq = null; go(scrVdTuyen, true); });
  });
  g('vtS', function () {
    var ops = []; for (var i = 1; i <= 6; i++) ops.push({ value: String(i), label: i + ' shipper', icon: '🛵' });
    sheet('Chia cho mấy shipper', ops, String(vtSoTuyen), function (o) { vtSoTuyen = parseInt(o.value, 10) || 2; vtKq = null; go(scrVdTuyen, true); });
  });
  g('vtL', function () {
    sheet('Lấy bánh ở đâu', [{ value: 'Bếp', label: 'Bếp Nguyễn Văn Trỗi', icon: '🍳' }, { value: 'Tiệm', label: 'Tiệm Trần Cao Vân', icon: '🏬' }], vtDiemLay, function (o) { vtDiemLay = o.value; vtKq = null; go(scrVdTuyen, true); });
  });
  g('vtChay', async function () {
    busy(true);
    try {
      vtKq = await api('vagabond.xep_tuyen.de_xuat_tuyen', { ngay: vdNgay, buoi: vtBuoiChon || '', so_tuyen: vtSoTuyen, diem_lay: vtDiemLay });
      busy(false); go(scrVdTuyen, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không xếp được tuyến'); }
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-map]'), function (b) {
    b.onclick = function () { var t = vtKq.tuyen[parseInt(b.getAttribute('data-map'), 10)]; if (t && t.link_chi_duong) window.open(t.link_chi_duong, '_blank'); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-chot]'), function (b) {
    b.onclick = async function () {
      var t = vtKq.tuyen[parseInt(b.getAttribute('data-chot'), 10)];
      if (!t) return;
      if (!vtShipper) { busy(true); try { vtShipper = await api('vagabond.van_don.ds_shipper'); } catch (e) { vtShipper = []; } busy(false); }
      sheet('Giao tuyến ' + t.tuyen + ' (' + t.so_don + ' đơn) cho ai', (vtShipper || []).map(function (x) { return { value: x.user, label: x.ten, icon: '🛵' }; }), '', async function (o) {
        busy(true);
        try {
          var kqT, thayT = {}; /* đơn vừa có người khác phân công thì hỏi lại, như gộp chuyến */
          t.diem.forEach(function (d) { thayT[d.name] = d.thay; });
          for (;;) {
            kqT = await api('vagabond.xep_tuyen.chot_tuyen', { tuyen: JSON.stringify([{ tuyen: t.tuyen, shipper: o.value, diem: t.diem.map(function (d) { return { name: d.name, thu_tu: d.thu_tu, gio_du_kien: d.gio_du_kien, km_chang: d.km_chang, tre: d.tre, thay: thayT[d.name] }; }) }]) });
            if (!kqT || !kqT.xung_dot) break;
            busy(false);
            if (!await vdHoiXungDot(kqT.xung_dot)) return;
            busy(true); thayT = kqT.thay;
          }
          busy(false); toast('Đã giao tuyến ' + t.tuyen + ' cho ' + o.label);
          vtKq.tuyen.splice(parseInt(b.getAttribute('data-chot'), 10), 1);
          go(scrVdTuyen, true);
        } catch (e) { busy(false); baoTin((e && e.message) || 'Chốt tuyến lỗi'); }
      });
    };
  });
}

// Trang chu cua site gio la app nhan vien (de app.thevagabondpatisserie.com
// mo ra la vao thang app). Rieng ten mien dat banh cua khach thi day ve /banh.
(function () {
  try {
    if ((location.hostname || '').indexOf('order') === 0 && location.pathname === '/') {
      location.replace('/banh');
    }
  } catch (eo) {}
})();

// Quet ma QR tren phieu in: /bep?vd=VD-2026-xxxxx mo thang van don do.
// Phai cho app boot xong (dang nhap + dung man chinh) roi moi nhay, nen doi
// theo nhip thay vi hen gio cung - 1,5 giay la chua kip.
(function () {
  var vdQR = null;
  try { vdQR = new URLSearchParams(location.search).get('vd'); } catch (e0) { return; }
  if (!vdQR) return;
  var n = 0;
  var hen = setInterval(function () {
    n++;
    if (n > 40) { clearInterval(hen); return; }
    try {
      if (S && S.stack && S.stack.length === 1 && root && (root.innerHTML || '').length > 400) {
        clearInterval(hen);
        history.replaceState({ vgbD: 0 }, '', location.pathname);
        go(function () { return scrVdView(vdQR); });
      }
    } catch (e1) {}
  }, 400);
})();

/* ------------------------------------------------ Phi giao hang book app ----
   Anh Viet 03/10/2026: gop phi tra cho cac app giao ngoai, chia theo app va
   theo thang, co nut xuat Excel.

   Pham vi anh Viet chot: CHI van don "Da giao" va CHI kenh ngoai. Don huy
   hay giao khong duoc thi app khong thu tien; shipper noi bo khong phai tien
   tra ra ngoai. Hai luat do nam o may chu, man nay chi ve lai.

   Vi sao bang la THANG x APP chu khong phai mot danh sach don: chi Dung xem
   man nay de biet thang nay tieu bao nhieu cho app nao, va app nao dang dat
   len. Danh sach tung don chi mo ra khi bam vao mot o. */

var paTu = null, paDen = null, paKhoang = 180, paApp = '';

function paKhoangNgay() {
  if (paTu || paDen) return { tu_ngay: paTu || '', den_ngay: paDen || today() };
  var d = new Date(); d.setDate(d.getDate() - (paKhoang - 1));
  return {
    tu_ngay: d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2),
    den_ngay: today(),
  };
}

function paTienO(v) {
  /* O trong thi de dau cham mo chu khong de so 0: mot bang day so 0 doc rat
     met, ma mat nguoi ta chi can luot qua la thay thang nao app nao co chay. */
  return v ? h(tienChuoi(v)) : '<span style="color:#c7ccd4">·</span>';
}

function paThangChu(t) {
  var p = String(t || '').split('-');
  return p.length === 2 ? ('Tháng ' + p[1] + '/' + p[0]) : h(t);
}

async function scrVdPhiApp() {
  frame('Phí giao hàng book app', '<div class="emp"><div class="e1">⏳</div><div>Đang cộng phí giao...</div></div>');
  var conMan = vgbManNay(scrVdPhiApp);
  var kq;
  var ts = paKhoangNgay();
  if (paApp) ts.app = paApp;
  try { kq = await api('vagabond.van_don.phi_book_app', ts); }
  catch (e) {
    if (!conMan()) return;
    frame('Phí giao hàng book app', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h((e && e.message) || 'Không tải được') + '</div></div>');
    return;
  }
  if (!conMan()) return;

  var hNgay = kmHangChip(
    [[30, '30 ngày'], [90, '3 tháng'], [180, '6 tháng'], [365, '1 năm']].map(function (x) {
      return posChipNut('data-pang="' + x[0] + '"', x[1], !paTu && !paDen && paKhoang === x[0]);
    }).join('')) + '<div class="lcg-tu" style="display:flex;flex-direction:row;align-items:center;gap:8px;margin-top:9px">' +
    '<input type="date" class="hin" id="paTu" value="' + h(ts.tu_ngay) + '" style="flex:1;margin:0;min-width:0">' +
    '<span style="color:#9aa1ad">đến</span>' +
    '<input type="date" class="hin" id="paDen" value="' + h(ts.den_ngay) + '" max="' + today() + '" style="flex:1;margin:0;min-width:0">' +
    '</div>';

  /* Chip loc theo app. Moi chip deo so chuyen cua app do trong khoang dang
     xem, de biet app nao dang chay nhieu ma khong phai mo bang ra dem. */
  var demApp = {};
  (kq.apps || []).forEach(function (a) { demApp[a.app] = a.don; });
  var chip = posChipNut('data-paapp=""', '📚 Mọi app', !paApp);
  (kq.app_co || []).forEach(function (a) {
    chip += posChipNut('data-paapp="' + h(a) + '"', h(a) + (demApp[a] ? ' ' + demApp[a] : ''), paApp === a);
  });
  var html = locGonThe([{ ten: 'App', tap: paApp, html: kmHangChip(chip) },
    { ten: 'Khoảng ngày', ngay: 1, mac: 2, chu: locGonKhoang(ts.tu_ngay, ts.den_ngay), html: hNgay }]);

  html += '<div class="card" style="padding:12px">' +
    '<div style="display:flex;gap:10px;flex-wrap:wrap">' +
    '<div style="flex:1;min-width:92px"><div style="color:#8a909b;font-size:12px">Số chuyến</div>' +
      '<div style="font-size:19px;font-weight:700">' + (kq.tong_don || 0) + '</div></div>' +
    '<div style="flex:1;min-width:110px"><div style="color:#8a909b;font-size:12px">Tổng phí</div>' +
      '<div style="font-size:19px;font-weight:700;color:#A33223">' + h(tienChuoi(kq.tong_tien) || '0') + '</div></div>' +
    '<div style="flex:1;min-width:110px"><div style="color:#8a909b;font-size:12px">Bình quân một chuyến</div>' +
      '<div style="font-size:19px;font-weight:700">' + h(tienChuoi(kq.bq_chung) || '0') + '</div></div>' +
    '</div>';
  if (kq.khong_khai_phi) {
    /* Khong doan ho con so: chi noi ro co bao nhieu chuyen chua khai phi, de
       nguoi doc biet tong o tren con thieu phan nao. */
    html += '<div style="margin-top:10px;padding:8px 10px;background:#FFF6E5;border-radius:8px;font-size:13px">' +
      '⚠️ ' + kq.khong_khai_phi + ' chuyến chưa khai phí giao. Tổng ở trên chưa gồm các chuyến này.</div>';
  }
  html += '</div>';

  var apps = kq.apps || [];
  if (!apps.length) {
    html += '<div class="emp"><div class="e1">🧾</div><div>Khoảng này chưa có chuyến nào book qua app.</div></div>';
  } else {
    html += '<div class="card" style="padding:0;overflow-x:auto">' +
      '<table style="width:100%;border-collapse:collapse;font-size:13px;min-width:' + (150 + apps.length * 110) + 'px">' +
      '<thead><tr style="background:#F4F6F9">' +
      '<th style="text-align:left;padding:9px 10px;position:sticky;left:0;background:#F4F6F9">Tháng</th>';
    apps.forEach(function (a) {
      html += '<th style="text-align:right;padding:9px 10px;white-space:nowrap">' + h(a.app) + '</th>';
    });
    html += '<th style="text-align:right;padding:9px 10px">Tổng</th></tr></thead><tbody>';
    (kq.bang || []).forEach(function (d) {
      html += '<tr style="border-top:1px solid #EEF0F3">' +
        '<td style="padding:9px 10px;white-space:nowrap;position:sticky;left:0;background:#fff">' +
        paThangChu(d.thang) + '<div style="color:#9aa1ad;font-size:11px">' + d.don + ' chuyến</div></td>';
      d.o.forEach(function (x) {
        html += '<td style="text-align:right;padding:9px 10px;white-space:nowrap" ' +
          'data-pao="' + h(d.thang) + '|' + h(x.app) + '">' + paTienO(x.tien) +
          (x.don ? '<div style="color:#9aa1ad;font-size:11px">' + x.don + ' chuyến</div>' : '') + '</td>';
      });
      html += '<td style="text-align:right;padding:9px 10px;font-weight:700;white-space:nowrap">' +
        h(tienChuoi(d.tien) || '0') +
        '<div style="color:#9aa1ad;font-size:11px;font-weight:400">bq ' + h(tienChuoi(d.bq) || '0') + '</div></td></tr>';
    });
    html += '<tr style="border-top:2px solid #E3E6EB;background:#FAFBFC">' +
      '<td style="padding:9px 10px;font-weight:700;position:sticky;left:0;background:#FAFBFC">TỔNG</td>';
    apps.forEach(function (a) {
      html += '<td style="text-align:right;padding:9px 10px;font-weight:700;white-space:nowrap">' +
        h(tienChuoi(a.tien) || '0') + '<div style="color:#9aa1ad;font-size:11px;font-weight:400">' +
        a.don + ' chuyến · bq ' + h(tienChuoi(a.bq) || '0') + '</div></td>';
    });
    html += '<td style="text-align:right;padding:9px 10px;font-weight:700">' +
      h(tienChuoi(kq.tong_tien) || '0') + '</td></tr></tbody></table></div>';
    html += '<div style="padding:2px 14px 10px;color:#9aa1ad;font-size:12px">' +
      'Bấm vào một ô để xem danh sách chuyến của tháng đó.</div>';
  }

  html += '<div class="card" style="padding:10px 12px">' +
    '<button class="btn" id="paXuat" style="width:100%">⬇️ Xuất Excel</button></div>';
  html += '<div style="padding:0 14px 16px;color:#9aa1ad;font-size:12px;line-height:1.5">' +
    'Chỉ tính vận đơn đã giao xong và đặt qua app ngoài. Đơn huỷ, đơn giao không được, ' +
    'shipper nội bộ và khách tự lấy không nằm trong bảng này.</div>';

  if (!conMan()) return;
  var b = frame('Phí giao hàng book app', html);

  function doiNgay() {
    var a = document.getElementById('paTu'), c = document.getElementById('paDen');
    paTu = (a && a.value) || null; paDen = (c && c.value) || null;
    go(scrVdPhiApp, true);
  }
  var it = document.getElementById('paTu'), id2 = document.getElementById('paDen');
  if (it) it.onchange = doiNgay;
  if (id2) id2.onchange = doiNgay;

  var bx = document.getElementById('paXuat');
  if (bx) bx.onclick = async function () {
    busy(true);
    try {
      var t2 = paKhoangNgay();
      if (paApp) t2.app = paApp;
      var f = await api('vagabond.van_don.phi_book_app_xuat_excel', t2);
      busy(false);
      bcTaiVe(f.ten_file, f.b64);
      toast('Đã tải ' + f.ten_file);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Xuất Excel lỗi'); }
  };

  b.addEventListener('click', function (e) {
    var ng = e.target.closest('[data-pang]');
    if (ng) { paKhoang = +ng.getAttribute('data-pang'); paTu = null; paDen = null; return go(scrVdPhiApp, true); }
    var ap = e.target.closest('[data-paapp]');
    if (ap) { paApp = ap.getAttribute('data-paapp') || ''; return go(scrVdPhiApp, true); }
    var o = e.target.closest('[data-pao]');
    if (o) {
      var p = (o.getAttribute('data-pao') || '').split('|');
      if (p.length === 2) return paChiTiet(p[0], p[1]);
    }
  });
}

async function paChiTiet(thang, app) {
  /* Mot thang la mot khoang ngay tron: lay ngay dau va ngay cuoi cua thang do
     roi hoi may chu, khong cat tu bang dang hien - bang chi giu con so gop. */
  var y = +String(thang).slice(0, 4), m = +String(thang).slice(5, 7);
  if (!y || !m) return;
  var cuoi = new Date(y, m, 0).getDate();
  var tu = thang + '-01', den = thang + '-' + ('0' + cuoi).slice(-2);
  busy(true);
  var kq;
  try { kq = await api('vagabond.van_don.phi_book_app', { tu_ngay: tu, den_ngay: den, app: app, chi_tiet: 1 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không tải được'); }
  busy(false);
  var ds = kq.don || [];
  if (!ds.length) return baoTin(paThangChu(thang) + ' không có chuyến nào của ' + app + '.');
  var noi = '<div style="max-height:62vh;overflow:auto">';
  ds.forEach(function (r) {
    noi += '<div style="padding:9px 2px;border-bottom:1px solid #EEF0F3;display:flex;gap:10px">' +
      '<div style="flex:1;min-width:0">' +
      '<div style="font-weight:600">' + h(r.name || '') + '</div>' +
      '<div style="color:#8a909b;font-size:12px">' + h(String(r.ngay_giao || '').slice(0, 10)) +
      (r.booking_id ? ' · ' + h(r.booking_id) : '') + '</div>' +
      (r.khach ? '<div style="color:#8a909b;font-size:12px">' + h(r.khach) + '</div>' : '') +
      '</div>' +
      '<div style="text-align:right;white-space:nowrap;font-weight:600">' +
      h(tienChuoi(r.phi_giao) || '0') + '</div></div>';
  });
  noi += '</div>';
  if (kq.con_nua) noi += '<div style="padding:8px 2px;color:#9aa1ad;font-size:12px">Còn nữa, bảng chỉ hiện 400 chuyến đầu. Xuất Excel để xem đủ.</div>';
  noi += '<div style="margin-top:10px;padding-top:10px;border-top:1px solid #EEF0F3;display:flex;justify-content:space-between;font-weight:700">' +
    '<span>' + ds.length + ' chuyến</span><span>' + h(tienChuoi(kq.tong_tien) || '0') + '</span></div>';
  /* Dung hopKhung chu khong dung baoTin: baoTin escape ca chuoi nen danh sach
     se hien ra duoi dang chu HTML. */
  var k = hopKhung(paThangChu(thang) + ' · ' + app, noi,
    '<button class="btn" data-padong style="flex:1;margin:0">Đóng</button>');
  k.box.onclick = function (e) { if (e.target.closest('.x') || e.target.closest('[data-padong]')) k.dong(); };
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
}
