/* ---------- 31. So nhan banh dau ngay cua cua hang ----------

Anh Viet 23/08/2026: cua hang D1 moi ngay phai tu go mot bang Excel roi chup
gui vao nhom Zalo. Man nay thay dung cai bang do: ton dau, cac dot nhan trong
ngay, va tong dang co.

So nay KHONG dung ton kho ERPNext va khong sinh but toan nao. Ly do day du
nam trong vagabond/nhan_banh.py, tom tat: 20 tren 46 mon banh nuong chua co
gia von nen phieu kho bi chan, va tai khoan doi ung cua nhap kho khong nguon
la 632 Gia von hang ban, nen nhap moi ngay se lam lai gop phinh ao. Khi BOM
xong va ke toan bat tru kho luc ban thi so nay sinh duoc phieu kho that.

v1091 (anh Việt chọn 27/12/2026 "Nơi nào nhận bánh nơi đó in"): màn mở ra là
danh sách bánh đã yêu cầu sản xuất cho hôm nay, sửa số nếu lệch rồi bấm một nút
vừa ghi sổ vừa in tem hộp (tên bánh, ngày đóng gói, nên dùng trước ngày). Bảng tồn đầu, các
đợt, chốt sổ nằm ở chip Sổ trong ngày, cùng màn này.
*/
var nb = { ngay: '', diem: '', bang: null, chon: {}, xem: 'tem', goi: 0, sua: {}, tt: '', nhom: '', tim: '' };

function nbHomNay() { return today(); }

function nbO(x) {
  /* Mot dong mon: ten, o ton dau, cac dot, va tong dang co. */
  var dot = '';
  for (var i = 1; i <= (nb.bang.so_dot || 0); i++) {
    var s = (x.cac_dot || {})[String(i)];
    dot += '<span class="nbd" data-dot="' + i + '" data-ma="' + h(x.ma_hang) + '">' +
      '<i>Đợt ' + i + '</i><b>' + (s > 0 ? s : '·') + '</b></span>';
  }
  var goi = (!x.ton_dau && x.goi_y_ton > 0)
    ? '<span class="nbg" data-goi="' + h(x.ma_hang) + '" data-so="' + x.goi_y_ton + '">hôm qua ' + x.goi_y_ton + '</span>' : '';
  return '<div class="nbr">' +
    (x.hinh ? '<img src="' + h(x.hinh) + '" loading="lazy">' : '<span class="nbi">🥐</span>') +
    '<div class="nbt"><div class="n1">' + h(x.ten_banh) + '</div>' +
    '<div class="n2">' + h(x.ma_hang) + '</div>' +
    '<div class="nbl">' +
    '<span class="nbd t" data-ton="' + h(x.ma_hang) + '"><i>Tồn đầu</i><b>' + (x.ton_dau > 0 ? x.ton_dau : '·') + '</b></span>' +
    dot + goi + '</div></div>' +
    '<div class="nbc"><b>' + (x.tong_co || 0) + '</b><i>đang có</i>' +
    ((nb.bang || {}).chi_doc ? '' : '<span class="nbx" data-xoa="' + h(x.ma_hang) + '">✕</span>') + '</div></div>';
}

async function nbTai() {
  /* In tem là việc của hôm nay; xem lại ngày cũ thì ở Sổ trong ngày. */
  if (nb.xem === 'tem' && nb.ngay !== nbHomNay()) nbSangNgay();
  var conMan = vgbManNay(scrNhanBanh), kq;
  busy(1);
  try { kq = await api('vagabond.nhan_banh.bang', { ngay: nb.ngay, diem: nb.diem }); }
  catch (e) {
    busy(0);
    if (!conMan()) return;
    frame('Nhận bánh', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>',
      { footer: '<button class="btn gh" id="nbThu">Thử lại</button>' });
    document.getElementById('nbThu').onclick = nbTai;
    return;
  }
  busy(0);
  if (!conMan()) return;
  nb.bang = kq;
  /* Dò máy in tem của đúng điểm này ngay bây giờ, để lúc bấm in không phải chờ. */
  var diem = (kq.noi_in || {}).diem || '';
  if (!kq.chi_doc) inNgamDo(0, diem).then(function () { if (conMan() && ((nb.bang || {}).noi_in || {}).diem === diem) nbMayVe(); });
  nbVe();
}

/* ---------- Nhận và in tem ---------- */

function nbSangNgay() { nb.ngay = nbHomNay(); nb.sua = {}; nb.xoaSo = false; nb.goi = 0; }

/* THUẦN: ngày đóng gói đang chọn. goi là số ngày lùi so với hôm nay. */
function nbNgayGoi() { return addDays(nbHomNay(), -(nb.goi || 0)); }

/* THUẦN: số đã nhận của một món trên bảng đang thấy. */
function nbDaCo(ma) { return (((nb.bang || {}).dong || []).filter(function (x) { return x.ma_hang === ma; })[0] || {}).tong_nhan || 0; }
/* Số gõ tay chỉ có nghĩa với đúng số đã nhận lúc gõ (moc). Sổ đổi rồi, vì người khác vừa ghi hay lần ghi
   trước đã vào sổ mà màn không nhận được trả lời, thì bỏ số cũ: giữ lại là lần bấm sau ghi gấp đôi. */
function nbSua(ma) { var s = nb.sua[ma], m = nbDaCo(ma); return s && s.moc === m ? s : (nb.sua[ma] = { moc: m }); }

/* THUẦN: số bánh và số tem đang điền cho một món chờ nhận. Bánh đóng hộp thì mỗi
   bánh một tem; bánh lẻ thì một tem cho cả khay, sửa được. */
function nbDangDien(c) {
  var s = nbSua(c.ma_hang);
  var so = s.so === undefined ? (nb.xoaSo ? 0 : c.dien_san) : s.so;
  var tem = c.moi_banh_mot_tem ? so : (s.tem === undefined ? 1 : s.tem);
  return { so: so, tem: so > 0 ? tem : 0 };
}

/* THUẦN: dòng khớp nhóm và ô tìm; bo là họ chip bỏ qua khi đếm cho chính họ đó. */
function nbLoc(ds, tt, bo) {
  return (ds || []).filter(function (x) {
    return (bo === 'tt' || !nb.tt || nb.tt === tt) && (bo === 'nhom' || locKhop(nb.nhom, x.nhom)) &&
      (!nb.tim || vgbKhop([x.ten_banh, x.ma_hang], nb.tim));
  });
}
function nbDaNhan() { return (nb.bang.dong || []).filter(function (x) { return x.tong_nhan > 0; }); }

/* THUẦN: việc của nút chính, chỉ tính những dòng đang hiện trên màn. */
function nbViec() {
  var ghi = nb.bang.tinh_trang === 'Da chot' ? [] : nbLoc(nb.bang.cho, 'cho').map(function (c) {
    var d = nbDangDien(c);
    return { ma_hang: c.ma_hang, so_luong: d.so, so_tem: d.tem, da_nhan: c.da_nhan };
  }).filter(function (d) { return d.so_luong > 0; });
  var cho = nbLoc(nbDaNhan(), 'da').filter(function (x) { return x.tem_cho > 0; });
  var tem = 0;
  ghi.forEach(function (d) { tem += d.so_tem; });
  cho.forEach(function (x) { tem += x.tem_cho; });
  return { ghi: ghi, in: cho.map(function (x) { return x.ma_hang; }), tem: tem };
}
function nbNhanNut(v) {
  if (v.ghi.length) return v.tem ? 'Đã nhận, in ' + money(v.tem) + ' tem' : 'Ghi đã nhận';
  return v.tem ? 'In ' + money(v.tem) + ' tem' : 'Chưa điền số bánh nào';
}

function nbChipTt(chu, mau) {
  var m = { xanh: '#dcfce7;color:#166534', vang: '#fef3c7;color:#854d0e', do: '#fee2e2;color:#991b1b' }[mau];
  return '<span style="display:inline-flex;align-items:center;font-size:13px;font-weight:700;border-radius:99px;padding:3px 10px;background:' + m + '">' + h(chu) + '</span>';
}
/* THUẦN: máy tính đang mở màn này có in được tem của điểm nhận đang chọn không, và phải làm gì.
   xong, co, may là kết quả dò QZ Tray; ten là máy in tem khớp điểm này. Trả {mau, chu, kho: kho nên đổi sang,
   qz: mời cài QZ Tray}. Anh Việt 28/12/2026: không bắt cài QZ Tray, chưa có thì in từ hộp thoại trình duyệt. */
function nbMayIn(noi, xong, co, may, ten, dienThoai) {
  noi = noi || {};
  var k = noi.kho_tem || {}, kho = (k.rong || 40) + ' x ' + (k.cao || 30) + 'mm';
  if (ten) return { mau: 'xanh', chu: 'Máy in tem sẵn sàng: ' + ten };
  if (!xong) return { mau: 'vang', chu: 'Đang tìm máy in tem trên máy này...' };
  var khac = co ? (noi.noi_khac || []).filter(function (x) {
    return may.some(function (t) { return String(t).toLowerCase().indexOf(String(x.manh).toLowerCase()) >= 0; });
  })[0] : null;
  if (khac) return { mau: 'vang', chu: 'Máy tính này đang nối máy in tem của ' + shortWh(khac.kho) + ', chưa phải của ' + shortWh(nb.diem) + '.', kho: khac.kho };
  if (!noi.co_may) return { mau: 'vang', chu: 'Điểm nhận này chưa khai máy in tem. Quản lý khai ở Cài đặt, mục Máy in.' };
  if (co) return { mau: 'vang', chu: 'Không thấy máy in tem của ' + shortWh(nb.diem) + ' trên máy tính này. Bấm in thì tự chọn máy, khổ ' + kho + '.' };
  if (dienThoai) return { mau: 'vang', chu: 'Điện thoại không nối máy in tem. Bấm Ghi trước, in sau rồi in trên máy tính.' };
  return { mau: 'vang', chu: 'Bấm in thì hộp in của trình duyệt hiện ra: chọn máy ' + (noi.may_tem || 'in tem') + ', khổ ' + kho + '.', qz: 1 };
}
function nbMayHtml() {
  var m = nbMayIn((nb.bang || {}).noi_in, IN_QZ.do_roi, IN_QZ.co, IN_QZ.may || [], IN_QZ.do_roi && IN_QZ.co ? inChonMay('tem') : '', /iPhone|iPad|Android/i.test(navigator.userAgent));
  return '<div class="nbw' + (m.mau === 'xanh' ? ' ok' : '') + '" style="font-size:13px;display:flex;align-items:center;gap:10px' + (m.mau === 'xanh' ? ';color:#134e4a' : '') + '"><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(m.chu) +
    (m.qz ? '<br><a href="https://qz.io/download/" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;min-height:44px;color:inherit;font-weight:700;text-decoration:underline">Cài QZ Tray để tem ra thẳng, khỏi hiện hộp in</a>' : '') + '</span>' +
    (m.kho ? '<button class="btn gh" data-nbdoi="' + h(m.kho) + '" style="width:auto;flex:none;margin:0;padding:0 12px;min-height:44px;font-size:14px">Đổi sang ' + h(shortWh(m.kho)) + '</button>' : '') + '</div>';
}
/* Chỉ thay dòng báo, không vẽ lại cả màn: người dùng có thể đang gõ số. */
function nbMayVe() { var o = document.getElementById('nbMay'); if (o) o.innerHTML = nbMayHtml(); }

/* Ô số gõ ngay trên dòng, kèm đơn vị; chạm vào là chọn cả số để gõ đè. */
function nbOSo(ten, ma, gt, donVi, nhan) {
  return '<label class="nbo">' +
    '<input type="text" inputmode="numeric" data-oso="tien" min="0" ' + ten + '="' + h(ma) + '" aria-label="' + h(nhan) + '" value="' + (gt || '') + '" placeholder="0" onfocus="this.select()" ' +
    'style="flex:1;width:100%;min-width:0;height:42px;border:0;outline:0;background:transparent;text-align:right;font:inherit;font-size:18px;font-weight:700;padding:0 6px 0 0;margin:0">' +
    '<span style="flex:none;width:34px;font-size:13px;color:#4b5563">' + donVi + '</span></label>';
}
function nbDongKhung(x, phu, chip, phai) {
  return '<div class="nbr" style="align-items:center">' + anhMon(x.hinh) + '<div class="nbt"><div class="n1">' + h(x.ten_banh) + '</div>' +
    '<div style="font-size:13px;color:#4b5563;margin:3px 0 6px">' + h(phu) + '</div>' + chip + '</div>' + phai + '</div>';
}
function nbDongCho(c) {
  var d = nbDangDien(c), coHan = c.han_ngay !== null && c.han_ngay !== undefined;
  var phu = c.da_nhan ? 'Đã nhận ' + money(c.da_nhan) + ' trên ' + money(c.so_luong) + ' bánh yêu cầu' :
    coHan ? 'Nên dùng trước ' + dmy(addDays(nbNgayGoi(), c.han_ngay)) : 'Yêu cầu ' + money(c.so_luong) + ' bánh';
  var chip = !coHan ? nbChipTt('Chưa có hạn dùng', 'do') : c.da_nhan ? nbChipTt('Còn thiếu ' + money(c.so_luong - c.da_nhan), 'vang') : nbChipTt('Chờ nhận', 'vang');
  return nbDongKhung(c, phu, chip, '<div style="flex:none;display:flex;flex-direction:column;gap:6px">' +
    nbOSo('data-nbso', c.ma_hang, d.so, 'bánh', 'Số bánh nhận, ' + c.ten_banh) +
    (c.moi_banh_mot_tem ? '' : nbOSo('data-nbtem', c.ma_hang, d.tem, 'tem', 'Số tem in, ' + c.ten_banh)) + '</div>');
}
function nbDongDa(x) {
  var phu = (x.han_dung ? 'Nên dùng trước ' + dmy(x.han_dung) + ' · ' : '') + 'nhận ' + money(x.tong_nhan) + ' bánh';
  var chip = x.tem_cho ? nbChipTt('Đã nhận, chưa in tem', 'vang') : nbChipTt(x.so_tem ? 'Đã nhận, in ' + money(x.so_tem) + ' tem' : 'Đã nhận', 'xanh');
  return nbDongKhung(x, phu, chip, '<button class="btn gh" data-nblai="' + h(x.ma_hang) + '" style="width:auto;flex:none;margin:0;padding:0 14px;min-height:44px;font-size:14px;white-space:nowrap">' + (x.tem_cho ? 'In tem' : 'In lại') + '</button>');
}

function nbTab() {
  return '<div style="padding:2px 14px 10px">' + kmHangChip(posChipNut('data-nbxem="tem"', 'Nhận và in tem', nb.xem === 'tem') +
    posChipNut('data-nbxem="so"', 'Sổ trong ngày', nb.xem === 'so')) + '</div>';
}
function nbDoiTab(e) {
  var t = e.target.closest('[data-nbxem]');
  if (!t) return false;
  if (t.dataset.nbxem !== nb.xem) { nb.xem = t.dataset.nbxem; nbTai(); }
  return true;
}

function nbVeTem() {
  var b = nb.bang, chot = b.tinh_trang === 'Da chot', da = nbDaNhan(), cho = b.cho || [];
  var hienCho = nbLoc(cho, 'cho'), hienDa = nbLoc(da, 'da');
  var nhom = [];
  cho.concat(da).forEach(function (x) { if (x.nhom && nhom.indexOf(x.nhom) < 0) nhom.push(x.nhom); });
  var cc = { ma: 'nbt', ho: [
      { k: 'tt', ds: [{ k: 'cho', ten: 'Chờ nhận' }, { k: 'da', ten: 'Đã nhận' }], dem: { cho: nbLoc(cho, 'cho', 'tt').length, da: nbLoc(da, 'da', 'tt').length }, chon: nb.tt, tatCa: 'Mọi trạng thái', mau: '#0d9488', hienDu: true },
      { k: 'nhom', nhieu: 1, ds: nhom.map(function (n) { return { k: n, ten: n }; }), dem: dsDemTheo(nbLoc(cho, 'cho', 'nhom').concat(nbLoc(da, 'da', 'nhom')), function (x) { return x.nhom; }), chon: nb.nhom, tatCa: 'Mọi nhóm bánh' }],
    tim: { gt: nb.tim, goiY: 'Tìm tên bánh' } };
  var goi = [0, 1].map(function (n) { return posChipNut('data-nbgoi="' + n + '"', n ? 'Hôm qua' : 'Hôm nay', nb.goi === n); }).join('') +
    posChipNut('data-nbgoi="khac"', nb.goi > 1 ? dmy(nbNgayGoi()) : 'Ngày khác', nb.goi > 1);
  var html = nbTab() + '<div class="card" style="padding:6px 14px"><div class="fld" data-a="diem" style="padding-left:0;background:none"><div class="fi">🏬</div>' +
    '<div class="ft"><div class="fl">Điểm nhận</div><div class="fv">' + h(shortWh(b.diem)) + '</div></div><div class="fc">&#8250;</div></div></div>' +
    '<div style="padding:0 14px 12px"><div style="font-size:14px;font-weight:700;margin:0 0 8px">Ngày đóng gói in trên tem</div>' + kmHangChip(goi) + '</div>' +
    '<div id="nbMay">' + nbMayHtml() + '</div>' +
    (chot ? '<div class="nbw" style="font-size:13px">Sổ hôm nay đã chốt, chỉ in lại tem được. Cần nhận thêm thì mở lại sổ ở Sổ trong ngày.</div>' : '');
  if (cho.length || da.length) {
    html += dsCongCu(cc);
    if (hienCho.length && !chot) html += '<div class="nbw ok" style="font-size:13px;color:#134e4a;display:flex;align-items:center;gap:10px"><span style="flex:1">Số điền sẵn theo <span style="white-space:nowrap">yêu cầu sản xuất hôm nay.</span><br><span style="white-space:nowrap">Bánh chưa về thì để 0.</span></span>' +
      '<button class="btn gh" data-nbxoaso="1" style="width:auto;flex:none;margin:0;padding:0 12px;min-height:44px;font-size:14px">' + (nb.xoaSo ? 'Điền lại' : 'Xoá hết số') + '</button></div>';
    html += '<div class="nbb">' + (chot ? '' : hienCho.map(nbDongCho).join('')) + hienDa.map(nbDongDa).join('') + '</div>';
    if (!(chot ? 0 : hienCho.length) && !hienDa.length) html += '<div class="emp"><div class="e2">Không có bánh nào khớp bộ lọc</div></div>';
  } else {
    html += '<div class="emp"><div class="e1">🥐</div><div class="e2">Hôm nay chưa có yêu cầu sản xuất nào cho kho này</div>' +
      '<div class="e3">Bếp vẫn giao bánh thì bấm Nhận món khác</div></div>';
  }
  var body = frame('Nhận bánh', html, { footer: '<button class="btn" id="nbIn"></button>' + (chot ? '' :
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:9px"><button class="btn gh" id="nbGhi" style="width:100%;max-width:none;margin:0;padding:0 8px">Ghi trước, in sau</button>' +
    '<button class="btn gh" id="nbThem" style="width:100%;max-width:none;margin:0;padding:0 8px">Nhận món khác</button></div>') });
  var nIn = document.getElementById('nbIn'), nGhi = document.getElementById('nbGhi');
  function nut() {
    var v = nbViec();
    nIn.textContent = nbNhanNut(v); nIn.disabled = !v.ghi.length && !v.tem;
    if (nGhi) nGhi.disabled = !v.ghi.length;
  }
  nut();
  nIn.onclick = function () { nbNhan(1); };
  if (nGhi) nGhi.onclick = function () { nbNhan(0); };
  if (!chot) document.getElementById('nbThem').onclick = nbChonMon;
  dsCongCuNoi(body, cc, function (ho, k) { nb[ho] = k; nbVe(); });
  body.oninput = function (e) {
    var o = e.target.closest('[data-nbso],[data-nbtem]'); if (!o) return;
    var laTem = o.dataset.nbtem !== undefined, ma = laTem ? o.dataset.nbtem : o.dataset.nbso, so = Math.max(0, parseInt(o.value, 10) || 0);
    nbSua(ma)[laTem ? 'tem' : 'so'] = so;
    if (laTem) return nut();
    var c = cho.filter(function (x) { return x.ma_hang === ma; })[0];
    var t = body.querySelector('[data-nbtem="' + ma + '"]');
    if (c && t) t.value = nbDangDien(c).tem || '';
    nut();
  };
  body.onclick = function (e) {
    if (nbDoiTab(e)) return;
    if (e.target.closest('[data-a="diem"]')) return nbChonDiem();
    var t = e.target.closest('[data-nbgoi]');
    if (t) {
      if (t.dataset.nbgoi !== 'khac') { nb.goi = +t.dataset.nbgoi; return nbVe(); }
      var o = [];
      for (var i = 2; i <= 7; i++) o.push({ value: i, label: dmy(addDays(nbHomNay(), -i)) });
      return sheet('Ngày đóng gói', o, nb.goi, function (x) { nb.goi = x.value; nbVe(); });
    }
    if (e.target.closest('[data-nbxoaso]')) { nb.xoaSo = !nb.xoaSo; nb.sua = {}; return nbVe(); }
    t = e.target.closest('[data-nbdoi]');
    if (t) return nbDoiDiem(t.dataset.nbdoi);
    t = e.target.closest('[data-nblai]');
    if (t) return nbInLai(t.dataset.nblai);
  };
}

/* Nút chính: ghi sổ các món vừa nhận rồi in luôn, gồm cả tem của lần ghi trước mà
   chưa in. Cửa sổ in của trình duyệt phải mở ngay trong cú chạm, trước mọi lượt chờ
   (xem đầu tệp 27-in-ngam.js). */
async function nbNhan(inLuon) {
  var v = nbViec(), w = null, tem = [];
  if (!v.ghi.length && !(inLuon && v.tem)) return;
  /* Màn mở từ hôm qua: số đang thấy là của ngày cũ, ghi vào là sai sổ. */
  if (nb.ngay !== nbHomNay()) { toast('Đã sang ngày mới, danh sách vừa tải lại. Kiểm lại số rồi bấm.', 5000); return nbTai(); }
  if (inLuon && v.tem) { w = inMoCuaSoNeuCan('tem'); if (w === 'chan') return; }
  busy(1);
  try {
    if (v.ghi.length) {
      nb.bang = await api('vagabond.nhan_banh.ghi_nhan', { ngay: nb.ngay, diem: nb.diem, cac_dong: JSON.stringify(v.ghi), ngay_dong_goi: nbNgayGoi(), da_in: inLuon ? 1 : 0 });
      if (inLuon) tem = nb.bang.tem || [];
      v.ghi.forEach(function (d) { delete nb.sua[d.ma_hang]; });
    }
    if (inLuon && v.in.length) {
      nb.bang = await api('vagabond.nhan_banh.in_tem', { ngay: nb.ngay, diem: nb.diem, cac_ma: JSON.stringify(v.in), ngay_dong_goi: nbNgayGoi() });
      tem = tem.concat(nb.bang.tem || []);
    }
  } catch (e) {
    toast(errMsg(e), 6000);
    if (!tem.length) {
      busy(0); if (w) w.close();
      await nbTai();
      if (v.ghi.some(function (d) { return nbDaCo(d.ma_hang) === d.da_nhan + d.so_luong; })) toast('Sổ đã có số bánh vừa nhập, đừng ghi lại. Tem chưa ra thì bấm In lại ở từng món.', 7000);
      return;
    }
  }
  busy(0); nbVe();
  if (tem.length) await nbInTem(tem, w); else if (w) w.close();
  if (v.ghi.length) toast('Đã ghi nhận ' + v.ghi.length + ' món' + (inLuon ? '' : '. Tem chưa in, mở màn này trên máy tính có máy in tem rồi bấm In.'), inLuon ? 2600 : 5000);
}

async function nbInLai(ma) {
  var x = nbDaNhan().filter(function (d) { return d.ma_hang === ma; })[0];
  if (!x) return;
  if (x.tem_cho) return nbLayTemIn(ma, 0, 0);
  if (x.so_tem < 2) return nbLayTemIn(ma, 0, 1);
  sheet('In lại tem ' + x.ten_banh, [{ value: 1, label: '1 tem' }, { value: 0, label: 'Đủ ' + money(x.so_tem) + ' tem' }], null,
    function (o) { nbLayTemIn(ma, o.value, 1); });
}
/* lai = 1 là in lại tem đã in; 0 là in tem đang chờ, máy khác in mất rồi thì máy chủ báo chứ không in lần nữa. */
async function nbLayTemIn(ma, chi, lai) {
  var w = inMoCuaSoNeuCan('tem'), tem;
  if (w === 'chan') return;
  busy(1);
  try { nb.bang = await api('vagabond.nhan_banh.in_tem', { ngay: nb.ngay, diem: nb.diem, cac_ma: JSON.stringify([ma]), ngay_dong_goi: nbNgayGoi(), in_lai: lai }); }
  catch (e) { busy(0); if (w) w.close(); toast(errMsg(e), 5000); return nbTai(); }
  busy(0);
  tem = nb.bang.tem || [];
  /* Rách một tem thì in một tem của lần nhận mới nhất. */
  if (chi) tem = tem.slice(-1).map(function (t) { return Object.assign({}, t, { n: chi }); });
  nbVe();
  await nbInTem(tem, w);
}

/* THUẦN: tờ tem hộp bánh. Mẫu vẽ cho 40 x 30mm, khổ khác thì phóng đều theo cạnh chật hơn. */
function nbTemHtml(ds, kho) {
  var k = Math.min(kho.rong / 40, kho.cao / 30), x = Number(kho.ngang) || 0, y = Number(kho.doc) || 0;
  function mm(n) { return Math.round(n * k * 100) / 100 + 'mm'; }
  /* In ngầm chụp bằng html2canvas: cỡ SVG phải nằm ở thuộc tính width, height, và SVG không được có margin
     (nó dời hình thêm một lần nữa, mã vạch mất đoạn bên phải, máy quét không đọc). Canh giữa bằng hộp bọc. */
  function ve(svg, rong, cao) { return String(svg || '').replace(/ (width|height)="[^"]*mm"/g, '').replace('<svg ', '<svg width="' + mm(rong) + '" height="' + mm(cao) + '" '); }
  /* Xuống dòng đúng cụm: tên dài thì phần sau dấu phẩy cuối ("size 12cm") đứng riêng một dòng. */
  function ten(s) { var i = s.lastIndexOf(', '); return i > 0 && s.length > 22 && s.length - i < 18 ? '<div>' + h(s.slice(0, i + 1)) + '</div><div>' + h(s.slice(i + 2)) + '</div>' : h(s); }
  var than = ds.map(function (t) {
    var dai = String(t.ten || '').length;
    return '<div class="tem"><img class="lg" src="' + location.origin + '/assets/vagabond/images/logo-den.svg" alt="">' +
      '<div class="tn" style="font-size:' + mm(dai > 40 ? 2.2 : dai > 30 ? 2.6 : 3) + '"><div>' + ten(String(t.ten || '')) + '</div></div>' +
      '<div class="r"><span>Đóng gói</span><b>' + h(dmy(t.dong_goi)) + '</b></div>' +
      '<div class="r"><span>Nên dùng trước</span><b>' + (t.han ? h(dmy(t.han)) : '.... / .... / ........') + '</b></div>' +
      /* bq_hinh, vach là SVG máy chủ tự vẽ (tem_lenh.py), không phải chữ người dùng gõ. */
      (t.bao_quan ? '<div class="bq">' + ve(t.bq_hinh, 2.9, 2.9) + '<span>' + h(t.bao_quan) + '</span></div>' : '') +
      (t.vach ? '<div class="mv">' + ve(t.vach, 28.25, 3.9) + '<i>' + h(t.ma_vach) + '</i></div>' : '') + '</div>';
  });
  return '<html><head><meta charset="utf-8"><title>Tem hộp bánh</title><style>' +
    '@page{size:' + kho.rong + 'mm ' + kho.cao + 'mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}' +
    'body{font-family:Arial,"Liberation Sans",sans-serif;color:#000;background:#fff}' +
    '.tem{width:' + kho.rong + 'mm;height:' + kho.cao + 'mm;overflow:hidden;display:flex;flex-direction:column;page-break-after:always;' +
    'padding:' + (1.3 * k + y) + 'mm ' + (2 * k - x) + 'mm ' + (1 * k - y) + 'mm ' + (2 * k + x) + 'mm}' +
    '.tem:last-child{page-break-after:auto}.lg{height:' + mm(4) + ';width:auto;margin:0 auto;display:block;flex:none}' +
    '.tn{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700;line-height:1.12;overflow:hidden;text-wrap:balance}.tn div{width:100%}' +
    '.r{flex:none;white-space:nowrap;display:flex;justify-content:space-between;align-items:center;border-top:.25mm solid #000;height:' + mm(3.45) + ';font-size:' + mm(2.45) + '}' +
    '.r b{font-size:' + mm(2.65) + '}.bq{flex:none;border-top:.25mm solid #000;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:' + mm(2.05) + ';height:' + mm(3.5) + '}' +
    '.bq .ic{flex:none}.bq span{margin-left:' + mm(0.9) + '}' +
    '.mv{flex:none;display:flex;flex-direction:column;align-items:center}.ean{display:block;flex:none}.mv i{display:block;font-style:normal;font-size:' + mm(1.7) + ';line-height:' + mm(2) + ';letter-spacing:.2mm}' +
    '</style></head><body>' + than.join('') + '</body></html>';
}
async function nbInTem(tem, w) {
  var kho = ((nb.bang || {}).noi_in || {}).kho_tem || { rong: 40, cao: 30 }, ds = [];
  tem.forEach(function (t) { for (var i = 0; i < t.n; i++) ds.push(t); });
  if (!ds.length) { if (w) w.close(); return; }
  /* In ngầm chụp cả xấp thành một ảnh rồi cắt: mỗi lượt không quá 1,2 mét tem, dài hơn là quá khổ ảnh trình duyệt vẽ được. */
  var lo = w ? ds.length : Math.max(1, Math.floor(1200 / kho.cao));
  for (var i = 0; i < ds.length; i += lo) await inTo('tem', 'Tem hộp bánh', nbTemHtml(ds.slice(i, i + lo), kho), kho.rong, 900, w, kho.cao);
}

/* ---------- Sổ trong ngày ---------- */

function nbVe() {
  if (nb.xem === 'tem' && !(nb.bang || {}).chi_doc) return nbVeTem();
  var b = nb.bang || { dong: [], so_dot: 0 };
  var chot = b.tinh_trang === 'Da chot';
  var tongCo = 0, tongNhan = 0;
  (b.dong || []).forEach(function (x) { tongCo += (x.tong_co || 0); tongNhan += (x.tong_nhan || 0); });

  var head = (b.chi_doc ? '' : nbTab()) + '<div class="card" style="padding:12px 14px">' +
    '<div class="fld" data-a="ngay" style="padding-left:0;background:none"><div class="fi">📅</div>' +
    '<div class="ft"><div class="fl">Ngày</div><div class="fv">' + h(dmy(b.ngay)) + '</div></div>' +
    '<div class="fc">&#8250;</div></div>' +
    '<div class="fld" data-a="diem" style="padding-left:0;background:none"><div class="fi">🏬</div>' +
    '<div class="ft"><div class="fl">Điểm nhận</div><div class="fv">' + h(shortWh(b.diem)) + '</div></div>' +
    '<div class="fc">&#8250;</div></div></div>';

  var tom = '<div class="nbs"><div><b>' + (b.dong || []).length + '</b><i>món</i></div>' +
    '<div><b>' + tongNhan + '</b><i>nhận trong ngày</i></div>' +
    '<div><b>' + tongCo + '</b><i>đang có</i></div></div>';

  var than = (b.dong || []).length
    ? '<div class="nbb">' + b.dong.map(nbO).join('') + '</div>'
    : '<div class="emp"><div class="e1">🥐</div><div class="e2">Chưa ghi món nào cho ngày này</div>' +
      '<div class="e3">Bấm "Nhận đợt mới" để ghi số bếp vừa giao</div></div>';

  var mach = b.chi_doc ? '<div class="nbw">Chỉ xem. Người có quyền ghi sổ nhận bánh mới được nhận và in tem.</div>' : chot
    ? '<div class="nbw">Sổ ngày này đã chốt. Cần sửa thì bấm Mở lại sổ.</div>'
    : '<div class="nbw ok">Bấm vào ô <b>Tồn đầu</b> hoặc ô <b>Đợt</b> để sửa số. Đếm xong cả ngày thì bấm Chốt sổ.</div>';

  var nut = b.chi_doc ? '' : chot
    ? '<button class="btn gh" id="nbMo">Mở lại sổ</button>'
    : '<button class="btn" id="nbThem">Nhận đợt mới</button>' +
      '<button class="btn gh" id="nbChot" style="margin-top:9px">Chốt sổ ngày này</button>';

  var b2 = frame('Nhận bánh', head + tom + mach + than, { footer: nut });

  b2.onclick = function (e) {
    if (nbDoiTab(e)) return;
    var a = e.target.closest('[data-a]');
    if (a) {
      if (a.dataset.a === 'ngay') {
        var o = [];
        for (var i = 0; i <= 14; i++) { var iso = addDays(today(), -i); o.push({ value: iso, label: dmy(iso) + (i === 0 ? ' (hôm nay)' : i === 1 ? ' (hôm qua)' : '') }); }
        return sheet('Chọn ngày', o, nb.ngay, function (x) { nb.ngay = x.value; nbTai(); });
      }
      if (a.dataset.a === 'diem') return nbChonDiem();
    }
    if (chot || b.chi_doc) return;
    var xo = e.target.closest('[data-xoa]');
    if (xo) return nbXoa(xo.dataset.xoa);
    var gy = e.target.closest('[data-goi]');
    if (gy) return nbSuaTon(gy.dataset.goi, gy.dataset.so);
    var tn = e.target.closest('[data-ton]');
    if (tn) return nbSuaTon(tn.dataset.ton, '');
    var dt = e.target.closest('[data-dot]');
    if (dt) return nbSuaDot(dt.dataset.ma, dt.dataset.dot);
  };
  var bt = document.getElementById('nbThem'); if (bt) bt.onclick = nbChonMon;
  var bc = document.getElementById('nbChot'); if (bc) bc.onclick = function () { nbChot(0); };
  var bm = document.getElementById('nbMo'); if (bm) bm.onclick = function () { nbChot(1); };
}

function nbDoiDiem(kho) { nb.diem = kho; nb.sua = {}; nb.nhom = ''; qdLuu('vgbNhanBanhKho_' + S.user, kho); nbTai(); }
async function nbChonDiem() {
  var kq = null;
  busy(1);
  try { kq = await api('vagabond.nhan_banh.diem_nhan', {}); } catch (e) { busy(0); return toast(errMsg(e)); }
  busy(0);
  sheet('Điểm nhận', (kq.ds || []).map(function (x) { return { value: x, label: shortWh(x), tim: x }; }),
    nb.diem, function (o) { nbDoiDiem(o.value); }, true);
}

async function nbSuaTon(ma, goi) {
  var v = await promptSheet('Tồn đầu ngày của món này', 'Nhập số đếm được', 'so', goi);
  if (v === null) return;
  var so = parseInt(v, 10);
  if (isNaN(so) || so < 0) return toast('Số không hợp lệ');
  busy(1);
  try { nb.bang = await api('vagabond.nhan_banh.dat_ton_dau', { ngay: nb.ngay, diem: nb.diem, ma_hang: ma, so_luong: so }); }
  catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0); nbVe(); toast('Đã lưu tồn đầu');
}

async function nbSuaDot(ma, dot) {
  var v = await promptSheet('Số nhận ở đợt ' + dot, 'Nhập 0 để xoá đợt này', 'so', (((nb.bang.dong || []).filter(function (x) { return x.ma_hang === ma; })[0] || {}).cac_dot || {})[String(dot)]);
  if (v === null) return;
  var so = parseInt(v, 10);
  if (isNaN(so) || so < 0) return toast('Số không hợp lệ');
  busy(1);
  try { nb.bang = await api('vagabond.nhan_banh.sua_so', { ngay: nb.ngay, diem: nb.diem, ma_hang: ma, dot: dot, so_luong: so }); }
  catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0); nbVe(); toast('Đã lưu');
}

async function nbXoa(ma) {
  var ok = await confirmSheet('Gỡ món này khỏi sổ hôm nay?', 'Xoá cả tồn đầu lẫn mọi đợt đã nhận của món. Không lấy lại được.', 'Gỡ món', true);
  if (!ok) return;
  busy(1);
  try { nb.bang = await api('vagabond.nhan_banh.xoa_mon', { ngay: nb.ngay, diem: nb.diem, ma_hang: ma }); }
  catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0); nbVe(); toast('Đã gỡ món');
}

async function nbChot(moLai) {
  if (!moLai) {
    var ok = await confirmSheet('Chốt sổ ngày ' + dmy(nb.ngay) + '?', 'Chốt rồi thì không ai sửa được nữa, để con số gửi đi không đổi sau lưng người đã đọc. Vẫn mở lại được nếu cần.', 'Chốt sổ');
    if (!ok) return;
  }
  busy(1);
  try { nb.bang = await api('vagabond.nhan_banh.chot_ngay', { ngay: nb.ngay, diem: nb.diem, mo_lai: moLai ? 1 : 0 }); }
  catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0); nbVe(); toast(moLai ? 'Đã mở lại sổ' : 'Đã chốt sổ');
}

/* Bang chon mon cho mot dot nhan. Mon hay nhan bay san len dau de khoi phai
   tim tung mon mot: bep giao gan nhu cung mot ro moi sang. */
async function nbChonMon() {
  var hay = [], tim = [];
  busy(1);
  try { hay = (await api('vagabond.nhan_banh.mon_hay_nhan', { diem: nb.diem })).ds || []; } catch (e) { hay = []; }
  busy(0);
  nb.chon = {};
  /* Số đã nhận lúc mở hộp này: gửi kèm để bấm lại sau khi rớt mạng không ghi gấp đôi. */
  var hong = false;
  var q = '', dsTim = [];

  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Nhận đợt ' + (nb.bang.dot_moi || 1) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:2px 14px 6px">' + srchBox('nbq', 'Tìm món...', '') + '</div>' +
    '<div style="padding:0 14px 6px;color:#6b7280;font-size:13px">Gõ số cho món bếp vừa giao. Món bỏ trống thì không ghi vào sổ.</div>' +
    '<div class="shl" id="nbl"></div>' +
    '<div style="padding:12px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<button class="btn" id="nbLuu">Ghi vào sổ</button></div>';
  var lst = box.querySelector('#nbl');

  function ve() {
    var ds = q ? dsTim : hay;
    lst.innerHTML = ds.length ? ds.map(function (x, i) {
      return '<div class="shi" style="align-items:center">' +
        (x.hinh ? '<img src="' + h(x.hinh) + '" style="width:38px;height:38px;object-fit:cover;border-radius:9px;flex:none;border:1px solid #e5e7eb" loading="lazy">' : '<span>🥐</span>') +
        '<span style="flex:1;min-width:0">' + h(x.ten_banh || x.item_name || x.name) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.ma_hang || x.name) + '</div></span>' +
        '<input class="nt" type="text" data-oso="1" min="0" inputmode="numeric" data-nbq="' + h(x.ma_hang || x.name) + '" value="' + (nb.chon[x.ma_hang || x.name] || '') + '" style="height:44px;width:74px;flex:none;text-align:center;padding:0 6px">' +
        '</div>';
    }).join('') : '<div class="emp"><div class="e2">' + (q ? 'Không tìm thấy món' : 'Chưa có món nào hay nhận, gõ tên món để tìm') + '</div></div>';
    var n = 0;
    for (var k in nb.chon) if (nb.chon[k] > 0) n++;
    var bl = document.getElementById('nbLuu');
    if (bl) { bl.disabled = !n; bl.textContent = n ? 'Ghi ' + n + ' món vào sổ' : 'Chưa gõ số cho món nào'; }
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); if (hong) nbTai(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;

  var oq = box.querySelector('#nbq');
  var hen = null;
  oq.oninput = function () {
    q = (oq.value || '').trim();
    if (hen) clearTimeout(hen);
    hen = setTimeout(async function () {
      if (!q) { dsTim = []; return ve(); }
      try { dsTim = ((await api('vagabond.nhan_banh.tim_mon', { tu_khoa: q, diem: nb.diem })).ds || []).map(function (x) { return { ma_hang: x.name, ten_banh: x.item_name, hinh: x.image }; }); }
      catch (e) { dsTim = []; }
      ve();
    }, 260);
  };
  lst.oninput = function (e) {
    var o = e.target.closest('[data-nbq]'); if (!o) return;
    var v = parseInt(o.value, 10);
    nb.chon[o.dataset.nbq] = (v > 0) ? v : 0;
    var n = 0;
    for (var k in nb.chon) if (nb.chon[k] > 0) n++;
    var bl = document.getElementById('nbLuu');
    if (bl) { bl.disabled = !n; bl.textContent = n ? 'Ghi ' + n + ' món vào sổ' : 'Chưa gõ số cho món nào'; }
  };
  document.getElementById('nbLuu').onclick = async function () {
    var cac = [];
    for (var k in nb.chon) if (nb.chon[k] > 0) cac.push({ ma_hang: k, so_luong: nb.chon[k], da_nhan: nbDaCo(k) });
    if (!cac.length) return toast('Chưa gõ số cho món nào');
    busy(1);
    try { nb.bang = await api('vagabond.nhan_banh.ghi_nhan', { ngay: nb.ngay, diem: nb.diem, cac_dong: JSON.stringify(cac) }); }
    catch (e) { busy(0); hong = true; return toast(errMsg(e), 4600); }
    busy(0); hong = false; dong(); nbVe(); toast('Đã ghi ' + cac.length + ' món vào sổ');
  };
}

async function scrNhanBanh() {
  if (qvChan('NBANH')) return;
  var conMan = vgbManNay(scrNhanBanh);
  vgbCss();
  if (!nb.ngay) nb.ngay = nbHomNay();
  /* Kho người này chọn lần trước, không có thì kho họ phụ trách. */
  if (!nb.diem) nb.diem = qdLuu('vgbNhanBanhKho_' + S.user) || khoGiuCuaToi()[0] || 'Kho D1 - TV';
  frame('Nhận bánh', '<div class="emp"><div class="e1">⏳</div></div>');
  if (qvHieuLuc()) {
    try {
      var diemDoc = await api('vagabond.nhan_banh.diem_nhan', {});
      if (!conMan()) return;
      if ((diemDoc.ds || []).indexOf(nb.diem) < 0) nb.diem = diemDoc.mac_dinh || '';
    } catch (e) { if (conMan()) frame('Nhận bánh', '<div class="emp">' + h(errMsg(e)) + '</div>'); return; }
  }
  await nbTai();
}
