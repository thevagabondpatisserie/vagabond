/* ---------- 48. Ban soan do: tu luu phieu dang soan tren may (v533) ----------

   Loan Anh bao anh Viet 27/09/2026: "cai file bao gia tren ERP lam ma khong
   bam luu vo tinh thoat ra hay may sap nguon la no mat het luon". Anh Viet
   chot: MOI man lap phieu deu phai co ban nhap, tu luu ngay tren may (khong
   doi mang, khong tao chung tu nhap tren may chu), mo lai thi hoi co lam
   tiep khong.

   Cach lam, gom ve MOT cho (bai hoc #205: dung di rai loi goi o tung man):
     - Moi man lap phieu khai mot dong trong SD_MAN: doc trang thai o dau,
       dat lai ra sao, luu thanh cong la goi ham may chu nao.
     - sdBoc boc ham man do. Khung app (frame, api, trang chu) duoc boc mot
       lan o cuoi tep nay, nen man nao cung di qua dung mot duong.
     - Ban nhap nam trong localStorage cua MAY DO, theo tung tai khoan, het
       han sau 14 ngay. Anh chup chua tai len (base64, File) KHONG luu: qua
       nang, day bo nho la hong ca ban nhap. Mo lai thi bao can chup lai.
     - Luu ngay sau khi go (tre 0,6 giay), truoc moi lan bam, khi roi man,
       khi an tab va khi dong trang. May sap nguon thi mat toi da 0,6 giay
       go cuoi cung.
     - Luu phieu thanh cong (dung ham may chu da khai) thi xoa ban nhap.
     - Mo lai man ma co ban nhap thi hoi: mo tiep, hay soan moi. Soan moi
       KHONG xoa ban cu, chi cat sang mot khoa rieng, van mo lai duoc tu the
       "Phieu dang soan do" tren trang chu. Khong nhanh nao lam mat ban nhap
       ma nguoi dung chua tu tay bo.

   Bat bien quan trong:
     - Chua dang ky thi KHONG luu gi. Dang ky chi xay ra SAU khi nguoi dung da
       tra loi cau hoi mo tiep hay soan moi, de mot cu bam trong hop hoi
       khong ghi de ban nhap cu bang to trang.
     - Trang thai doc ra la null (man vua roi da xoa trang thai cua no) thi
       giu nguyen ban da luu, khong ghi to rong de len. */

var SD_TIEN_TO = 'vgbSoanDo:';
var SD_HAN_NGAY = 14;
var SD_CHO_MS = 600;
var SD_DAU_BO = '__vgbSoanDoBo__';
var SD_BO_KIEU = { file: 1, password: 1, hidden: 1, button: 1, submit: 1, reset: 1, image: 1 };
var SD = {
  dk: '', loai: '', man: '', ma: '', fn: null, args: [], nen: '', hopEl: null, laHop: 0,
  daGhi: 0, oCu: null, roi: null, moNgay: null, ghepCho: null, hen: 0, baoDay: 0
};
var SD_MAN = {};
var SD_BOC = {};

/* ---- kho tren may ---- */
function sdKho() { try { return window.localStorage || null; } catch (e) { return null; } }
function sdNguoi() {
  var u = '';
  try { u = String((S && S.user) || ''); } catch (e) { }
  return (u && u !== 'Guest') ? u : '';
}
function sdKhoa(loai, ma) { return SD_TIEN_TO + sdNguoi() + ':' + loai + ':' + (ma ? String(ma) : 'moi'); }
function sdDoc(k) {
  var ls = sdKho(); if (!ls || !k) return null;
  try { var r = JSON.parse(ls.getItem(k) || 'null'); return (r && r.v === 1 && r.js) ? r : null; }
  catch (e) { return null; }
}
function sdXoa(k) { var ls = sdKho(); if (!ls || !k) return; try { ls.removeItem(k); } catch (e) { } }
function sdGhi(k, rec) {
  var ls = sdKho(); if (!ls || !k) return false;
  try { ls.setItem(k, JSON.stringify(rec)); return true; }
  catch (e) {
    /* Day bo nho: bao MOT lan, khong tu xoa ban nhap nao khac de lay cho. */
    if (!SD.baoDay) { SD.baoDay = 1; try { toast('Máy hết chỗ lưu bản nháp. Bấm Lưu phiếu sớm giúp nhé.', 6000); } catch (e2) { } }
    return false;
  }
}
/* Moi ban nhap cua tai khoan dang dung, moi nhat truoc. Ban qua han thi xoa. */
function sdDs() {
  var ls = sdKho(), u = sdNguoi(), ra = [];
  if (!ls || !u) return ra;
  var dau = SD_TIEN_TO + u + ':', han = Date.now() - SD_HAN_NGAY * 864e5, cac = [];
  try { for (var i = 0; i < ls.length; i++) { var k = ls.key(i); if (k && k.indexOf(dau) === 0) cac.push(k); } }
  catch (e) { return ra; }
  cac.forEach(function (k) {
    var r = sdDoc(k);
    if (!r || !(r.luc > han)) { sdXoa(k); return; }
    r.khoa = k; ra.push(r);
  });
  ra.sort(function (a, b) { return b.luc - a.luc; });
  return ra;
}

/* ---- chup va dat lai ---- */
function sdLoc(dem) {
  return function (k, v) {
    if (v && typeof v === 'object') {
      if (v.nodeType) return undefined;
      if (typeof Blob !== 'undefined' && v instanceof Blob) { dem.n++; return SD_DAU_BO; }
    }
    if (typeof v === 'string' && (v.length > 60000 || (v.length > 400 && /^data:[a-z]+\/[a-z0-9.+-]+;base64,/i.test(v)))) {
      dem.n++; return SD_DAU_BO;
    }
    return v;
  };
}
/* Bo dau "anh da bo": phan tu mang mang dau thi bo ca phan tu (vi du mot anh
   {ten, b64}), thuoc tinh mang dau thi bo thuoc tinh do. */
function sdCoDau(o) { for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k) && o[k] === SD_DAU_BO) return true; return false; }
function sdBoDau(x) {
  if (Array.isArray(x)) {
    var ra = [];
    x.forEach(function (p) {
      if (p === SD_DAU_BO) return;
      if (p && typeof p === 'object' && !Array.isArray(p) && sdCoDau(p)) return;
      ra.push(sdBoDau(p));
    });
    return ra;
  }
  if (x && typeof x === 'object') {
    Object.keys(x).forEach(function (k) { if (x[k] === SD_DAU_BO) delete x[k]; else x[k] = sdBoDau(x[k]); });
  }
  return x;
}
function sdMoJs(rec) {
  try { var v = JSON.parse(rec.js); return { s: sdBoDau(v.s), o: v.o || {} }; }
  catch (e) { return { s: null, o: {} }; }
}

function sdKieu(el) { return String(el.type || (el.getAttribute && el.getAttribute('type')) || '').toLowerCase(); }
/* Khoa on dinh cua mot o nhap: id, roi name, roi thuoc tinh data- dau tien.
   KHONG dung vi tri: danh sach ca hay dong hang doi thu tu thi so thu tu
   tro nham sang o khac. */
function sdKhoaO(el) {
  if (el.id) return '#' + el.id;
  var ty = sdKieu(el);
  var nm = el.getAttribute && el.getAttribute('name');
  if (nm) return 'n:' + nm + (ty === 'radio' ? '=' + el.value : '');
  var tt = el.attributes || [];
  for (var i = 0; i < tt.length; i++) {
    /* data-sl, data-oso chỉ là kiểu gõ số, mọi ô giống nhau: lấy làm khoá thì các ô đè số lên nhau (v1056). */
    if (tt[i] && String(tt[i].name).indexOf('data-') === 0 && !/^data-(sl|oso|khong-ngan)$/.test(tt[i].name)) return '@' + tt[i].name + '=' + tt[i].value;
  }
  return '';
}
function sdCacO(goc) {
  var ra = [];
  if (!goc || !goc.querySelectorAll) return ra;
  var ds = goc.querySelectorAll('input,textarea,select');
  for (var i = 0; i < ds.length; i++) {
    var el = ds[i];
    if (SD_BO_KIEU[sdKieu(el)]) continue;
    if (el.closest && el.closest('.srch')) continue;
    var k = sdKhoaO(el);
    if (k) ra.push([k, el]);
  }
  return ra;
}
function sdDocO(goc) {
  var ra = {};
  sdCacO(goc).forEach(function (p) {
    if (Object.prototype.hasOwnProperty.call(ra, p[0])) return;
    var el = p[1], ty = sdKieu(el);
    ra[p[0]] = (ty === 'checkbox' || ty === 'radio') ? (el.checked ? 1 : 0) : String(el.value == null ? '' : el.value);
  });
  return ra;
}
function sdPhat(el) {
  ['input', 'change'].forEach(function (t) {
    try {
      var ev;
      try { ev = new Event(t, { bubbles: true }); }
      catch (e) { ev = document.createEvent('Event'); ev.initEvent(t, true, true); }
      el.dispatchEvent(ev);
    } catch (e2) { }
  });
}
function sdApO(goc, o, phat) {
  var n = 0;
  if (!o) return n;
  sdCacO(goc).forEach(function (p) {
    if (!Object.prototype.hasOwnProperty.call(o, p[0])) return;
    var el = p[1], ty = sdKieu(el), v = o[p[0]];
    if (ty === 'checkbox' || ty === 'radio') {
      if (!!el.checked === !!v) return;
      el.checked = !!v;
    } else {
      if (String(el.value) === String(v)) return;
      el.value = v;
    }
    n++;
    if (phat) sdPhat(el);
  });
  return n;
}

function sdDinh() { return S.stack[S.stack.length - 1]; }
function sdConGan(el) {
  if (!el) return false;
  if (typeof el.isConnected === 'boolean') return el.isConnected;
  for (var n = el; n; n = n.parentNode) if (n === document.body) return true;
  return false;
}
function sdHopHien() {
  var cfg = SD_MAN[SD.loai];
  var el = null;
  try { el = (cfg && cfg.hop) ? cfg.hop() : SD.hopEl; } catch (e) { el = null; }
  return (el && sdConGan(el)) ? el : null;
}
function sdGoc() { return SD.laHop ? sdHopHien() : document.getElementById('vgbBody'); }

function sdChup(loai, goc) {
  var cfg = SD_MAN[loai]; if (!cfg) return null;
  /* KHONG goi ham doc o nhap cua man (bgDoc, dsTayDoc...): vai ham gan ''
     cho o khong tim thay, ma luc man dang ve tam dong ho cat thi chua co o
     nao, goi vao la xoa trang trang thai that. Chu dang go nam trong so lieu
     o (o) va duoc dien lai sau khi ve. */
  var s = null;
  if (cfg.lay) {
    try { s = cfg.lay(); } catch (e) { return null; }
    if (s == null) return null;
  } else if (!goc) return null;
  /* Man giu TOAN BO trang thai trong lay (khongO) thi khong chup o nhap: dien
     lai so cu vao o se de len so moi cua may (v646 Codex 549, Gom yeu cau mua). */
  var o = cfg.khongO ? {} : sdDocO(goc);
  /* Man dang ve tam dong ho cat (chua co o nao) thi giu so lieu o cua lan
     truoc, khong ghi de bang to rong. */
  if (!Object.keys(o).length && SD.oCu && loai === SD.loai) o = SD.oCu;
  var dem = { n: 0 }, js;
  try { js = JSON.stringify({ s: s, o: o }, sdLoc(dem)); } catch (e) { return null; }
  return { js: js, anh: dem.n, o: o, s: s };
}

function sdMa(cfg, args) {
  try { return cfg.ma ? String(cfg.ma(args) || '') : ''; } catch (e) { return ''; }
}
function sdArgs(a) { try { return JSON.parse(JSON.stringify(a || [])); } catch (e) { return []; } }

function sdDangKy(loai, man, dk, fn, args, nen, ma, laHop, hopEl) {
  if (SD.hen) { clearTimeout(SD.hen); SD.hen = 0; }
  SD.dk = dk; SD.loai = loai; SD.man = man; SD.fn = fn || null; SD.args = args || [];
  SD.nen = nen || ''; SD.ma = ma || ''; SD.laHop = laHop ? 1 : 0; SD.hopEl = hopEl || null;
  SD.daGhi = 0; SD.oCu = null;
}
function sdThoi() {
  if (SD.hen) { clearTimeout(SD.hen); SD.hen = 0; }
  SD.dk = ''; SD.fn = null; SD.hopEl = null; SD.laHop = 0; SD.oCu = null;
}

/* dangRoi: goi tu khung luc DANG roi man. Luc do chong da doi (nut lui da
   cat nac, man moi da day len) nhung o nhap cua man cu van con tren trang,
   nen van chup duoc va phai chup ngay. */
function sdLuuNgay(dangRoi) {
  if (SD.hen) { clearTimeout(SD.hen); SD.hen = 0; }
  if (!SD.dk) return;
  if (SD.laHop) { if (!sdHopHien()) { sdThoi(); return; } }
  else if (!dangRoi && sdDinh() !== SD.fn) return;
  var c = sdChup(SD.loai, sdGoc());
  if (!c) return;
  if (Object.keys(c.o).length) SD.oCu = c.o;
  if (c.js === SD.nen) {
    /* Nguoi dung sua roi lai tra ve dung nhu luc mo: khong con gi de giu. */
    if (SD.daGhi) { sdXoa(SD.dk); SD.daGhi = 0; }
    return;
  }
  var cfg = SD_MAN[SD.loai] || {};
  var td = '';
  try { td = cfg.tieuDe ? String(cfg.tieuDe(JSON.parse(c.js).s, c.o) || '') : ''; } catch (e) { td = ''; }
  var rec = {
    v: 1, loai: SD.loai, man: SD.man, ma: SD.ma, args: sdArgs(SD.args),
    luc: Date.now(), tieu_de: td.slice(0, 140), anh: c.anh, js: c.js
  };
  if (sdGhi(SD.dk, rec)) SD.daGhi = 1;
}
/* Nút Tải lại (01): màn đang đứng có được phần này theo dõi không, và có gì khác lúc mở không. */
function sdDangGiu() { return !!(SD.dk && !SD.laHop && sdDinh() === SD.fn); }
function sdDangDo() {
  if (!sdDangGiu()) return false;
  sdLuuNgay();
  var c = sdChup(SD.loai, sdGoc());
  return !!(c && c.js !== SD.nen);
}
function sdHen() {
  if (!SD.dk) return;
  if (SD.hen) clearTimeout(SD.hen);
  SD.hen = setTimeout(function () { sdLuuNgay(); }, SD_CHO_MS);
}

/* Luu phieu thanh cong: xoa ban nhap, thoi theo doi. */
function sdDaLuu(dk) {
  sdXoa(dk);
  if (SD.dk === dk) sdThoi();
  if (SD.roi && SD.roi.dk === dk) SD.roi = null;
}
function sdLaLuu(loai, method, args) {
  var cfg = SD_MAN[loai]; if (!cfg || !cfg.luu) return false;
  for (var i = 0; i < cfg.luu.length; i++) {
    var l = cfg.luu[i];
    if (typeof l === 'function' ? l(method, args || {}) : l === method) return true;
  }
  return false;
}
/* May chu tra ve thanh cong CHUA chac da co phieu: nop_quy.tao va
   tao_theo_ngay tra {can_ly_do: 1} truoc khi insert de man hoi ly do lech,
   roi goi lai (Codex #378). Mot cho duy nhat quyet "da tao that chua": co
   hoi them (can_ly_do) hoac bao ok: 0 thi CHUA, giu nguyen ban nhap. */
function sdDaTaoPhieu(kq) {
  if (kq && typeof kq === 'object') {
    if (kq.can_ly_do) return false;
    if (kq.ok === 0 || kq.ok === false) return false;
  }
  return true;
}
/* Mot phieu insert thang bang frappe.client.insert: chi tinh la luu khi dung
   doctype, vi cung man do con insert mau don, tep dinh kem... */
function sdChen(dt) {
  return function (m, a) { return m === 'frappe.client.insert' && !!(a && a.doc && a.doc.doctype === dt); };
}

/* Tra trang thai da luu vao cho man doc: dat thang, hoac hen de man tu ghep
   khi no dung xong trang thai tu may chu (sdGhep). */
function sdNapLai(cfg, loai, v, args) {
  if (cfg.ghep) SD.ghepCho = { loai: loai, s: v.s };
  else if (cfg.dat && v.s != null) cfg.dat(v.s, args || []);
}
/* Man nao dung trang thai ngay trong ham cua no (nhap kho theo phieu, form
   hoan tien...) thi goi ham nay ngay sau khi dung xong, truoc khi ve. */
function sdGhep(loai, giaTri) {
  var g = SD.ghepCho;
  if (!g || g.loai !== loai || g.s == null) return giaTri;
  SD.ghepCho = null;
  var cfg = SD_MAN[loai];
  try { return (cfg && typeof cfg.ghep === 'function') ? cfg.ghep(giaTri, g.s) : g.s; }
  catch (e) { return giaTri; }
}

function sdGio(ms) {
  var d = new Date(ms), p = function (n) { return (n < 10 ? '0' : '') + n; };
  return p(d.getHours()) + ':' + p(d.getMinutes()) + ' ngày ' + p(d.getDate()) + '/' + p(d.getMonth() + 1);
}
function sdBaoAnh(rec) {
  if (rec && rec.anh) { try { toast('Đã mở lại bản nháp. Ảnh chụp chưa lưu được trong bản nháp, chụp lại giúp nhé.', 6000); } catch (e) { } }
  else { try { toast('Đã mở lại bản đang soạn lúc ' + sdGio(rec.luc), 3500); } catch (e) { } }
}
function sdHoi(cfg, rec) {
  return hoiChon('Có ' + (cfg.ten || 'phiếu').toLowerCase() + ' đang soạn dở',
    'Máy đã tự lưu bản nháp lúc <b>' + h(sdGio(rec.luc)) + '</b>' +
    (rec.tieu_de ? ': <b>' + h(rec.tieu_de) + '</b>' : '') + '. Mở tiếp để làm nốt, không phải gõ lại.',
    [
      { k: 'tiep', icon: '📝', nhan: 'Mở tiếp bản đang soạn',
        mo_ta: 'Điền lại đúng những gì đã gõ' + (rec.anh ? '. Ảnh chụp cần chụp lại' : '') },
      { k: 'moi', icon: '📄', nhan: 'Soạn mới từ đầu',
        mo_ta: 'Bản cũ vẫn giữ ở mục Phiếu đang soạn dở trên trang chủ' }
    ]);
}
/* Soan moi: chuyen ban cu sang khoa rieng, KHONG xoa. */
function sdCatRieng(dk, rec) {
  if (sdGhi(dk + '~' + rec.luc, rec)) sdXoa(dk);
}

/* ---- boc man hinh ---- */
async function sdMoMan(loai, ten, goc, self, args, top) {
  var cfg = SD_MAN[loai];
  var mo = SD.moNgay; SD.moNgay = null;
  if (mo && mo.loai !== loai) mo = null;
  var rec = mo ? sdDoc(mo.dk) : null;
  var v = rec ? sdMoJs(rec) : null;
  if (v) sdNapLai(cfg, loai, v, args);
  var kq = await goc.apply(self, args);
  SD.ghepCho = null;
  if (sdDinh() !== top) return kq;
  if (v) {
    /* Mo tu the tren trang chu: khong hoi nua, nguoi ta vua chon ban nay. */
    sdDangKy(loai, ten, mo.dk, top, args, '', rec.ma);
    SD.daGhi = 1;
    sdApO(sdGoc(), v.o, cfg.phat);
    sdBaoAnh(rec);
    return kq;
  }
  var ma = sdMa(cfg, args), dk = sdKhoa(loai, ma);
  if (!sdNguoi()) return kq;
  var c = sdChup(loai, document.getElementById('vgbBody'));
  var nen = c ? c.js : '';
  var cu = sdDoc(dk);
  /* Mở ra đã có sẵn dữ liệu mang từ phiếu khác sang: đó là thay đổi chưa lưu, ghi bản nháp ngay. Bản cũ của đơn này cất riêng, không hỏi. */
  var san = cfg.coSan ? cfg.coSan() : null;
  if (san) {
    if (cu && cu.js !== nen) sdCatRieng(dk, cu);
    sdDangKy(loai, ten, dk, top, args, '', ma);
    sdLuuNgay();
    /* Ghi được bản nháp ở đây rồi mới bỏ bản ở phiếu gửi. */
    if (SD.daGhi && san.nguon && san.nguon !== dk) sdXoa(san.nguon);
    return kq;
  }
  if (!cu || cu.js === nen) {
    sdDangKy(loai, ten, dk, top, args, nen, ma);
    if (cu) SD.daGhi = 1;
    return kq;
  }
  var chon = await sdHoi(cfg, cu);
  if (sdDinh() !== top) return kq;
  if (chon === 'tiep') {
    var v2 = sdMoJs(cu);
    sdDangKy(loai, ten, dk, top, args, nen, ma);
    SD.daGhi = 1;
    sdNapLai(cfg, loai, v2, args);
    await goc.apply(self, args);
    SD.ghepCho = null;
    sdApO(sdGoc(), v2.o, cfg.phat);
    sdBaoAnh(cu);
    return kq;
  }
  sdCatRieng(dk, cu);
  sdDangKy(loai, ten, dk, top, args, nen, ma);
  return kq;
}

function sdBoc(loai, ten, goc) {
  var boc = async function () {
    var args = Array.prototype.slice.call(arguments), self = this;
    var top = sdDinh();
    /* Van la ban dang soan: ve lai sau khi chon, sang buoc sau, lui buoc truoc. */
    if (SD.dk && !SD.laHop && SD.loai === loai) {
      SD.fn = top; SD.man = ten; SD.args = args;
      return goc.apply(self, args);
    }
    /* Quay ve tu man con (chon khach, chon hang...): dang ky lai im lang. */
    if (SD.roi && SD.roi.loai === loai && SD.roi.fn === top) {
      var r0 = SD.roi; SD.roi = null;
      sdDangKy(loai, ten, r0.dk, top, args, r0.nen, r0.ma);
      SD.daGhi = r0.daGhi; SD.oCu = r0.oCu;
      return goc.apply(self, args);
    }
    return sdMoMan(loai, ten, goc, self, args, top);
  };
  SD_BOC[ten] = boc;
  return boc;
}

function sdCacHop() { try { return Array.prototype.slice.call(document.querySelectorAll('.sh')); } catch (e) { return []; } }
function sdHopMoi(truoc) {
  var nay = sdCacHop();
  for (var i = nay.length - 1; i >= 0; i--) if (truoc.indexOf(nay[i]) < 0) return nay[i];
  return null;
}
function sdBocHop(loai, ten, goc) {
  var boc = async function () {
    var args = Array.prototype.slice.call(arguments), self = this, cfg = SD_MAN[loai];
    if (SD.dk) { if (SD.hen) sdLuuNgay(); sdThoi(); }
    var mo = SD.moNgay; SD.moNgay = null;
    if (mo && mo.loai !== loai) mo = null;
    var rec = mo ? sdDoc(mo.dk) : null;
    var v = rec ? sdMoJs(rec) : null;
    var truoc = sdCacHop();
    if (v) sdNapLai(cfg, loai, v, args);
    var kq = await goc.apply(self, args);
    SD.ghepCho = null;
    var hop = cfg.hop ? cfg.hop() : sdHopMoi(truoc);
    if (!hop || !sdConGan(hop)) return kq;
    if (v) {
      sdDangKy(loai, ten, mo.dk, null, args, '', rec.ma, 1, hop);
      SD.daGhi = 1;
      sdApO(hop, v.o, cfg.phat);
      sdBaoAnh(rec);
      return kq;
    }
    var ma = sdMa(cfg, args), dk = sdKhoa(loai, ma);
    if (!sdNguoi()) return kq;
    var c = sdChup(loai, hop), nen = c ? c.js : '';
    var cu = sdDoc(dk);
    if (!cu || cu.js === nen) {
      sdDangKy(loai, ten, dk, null, args, nen, ma, 1, hop);
      if (cu) SD.daGhi = 1;
      return kq;
    }
    var chon = await sdHoi(cfg, cu);
    if (!sdConGan(hop) && !(cfg.hop && cfg.hop())) return kq;
    if (chon === 'tiep') {
      var v2 = sdMoJs(cu);
      try { if (cfg.dong) cfg.dong(); else hop.remove(); } catch (e) { }
      truoc = sdCacHop();
      sdNapLai(cfg, loai, v2, args);
      await goc.apply(self, args);
      SD.ghepCho = null;
      hop = cfg.hop ? cfg.hop() : sdHopMoi(truoc);
      if (!hop) return kq;
      sdDangKy(loai, ten, dk, null, args, nen, ma, 1, hop);
      SD.daGhi = 1;
      sdApO(hop, v2.o, cfg.phat);
      sdBaoAnh(cu);
      return kq;
    }
    sdCatRieng(dk, cu);
    sdDangKy(loai, ten, dk, null, args, nen, ma, 1, hop);
    return kq;
  };
  SD_BOC[ten] = boc;
  return boc;
}

/* ---- the "Phieu dang soan do" tren trang chu ---- */
function sdVeThe() {
  if (sdDinh() !== scrHome) return;
  var body = document.getElementById('vgbBody');
  if (!body) return;
  var cu = document.getElementById('sdThe');
  if (cu) cu.remove();
  var ds = sdDs().filter(function (r) { return !!SD_MAN[r.loai]; });
  if (!ds.length) return;
  var the = document.createElement('div');
  the.id = 'sdThe';
  var html = '<div class="sec">Phiếu đang soạn dở (' + ds.length + ')</div><div class="card">';
  ds.forEach(function (r) {
    var cfg = SD_MAN[r.loai];
    html += '<div class="hub" data-sdmo="' + h(r.khoa) + '"><div class="hi">📝</div>' +
      '<div class="ht"><div class="h1">' + h(cfg.ten + (r.tieu_de ? ' · ' + r.tieu_de : '')) + '</div>' +
      '<div class="h2">Tự lưu lúc ' + h(sdGio(r.luc)) + (r.anh ? ' · ảnh cần chụp lại' : '') + '. Bấm để làm tiếp</div></div>' +
      '<button class="ic" data-sdbo="' + h(r.khoa) + '" aria-label="Bỏ bản nháp" ' +
      'style="flex:none;width:44px;height:44px;min-width:44px;border:0;background:none;color:#a0a6b4;font-size:18px">&times;</button></div>';
  });
  html += '</div>';
  the.innerHTML = html;
  the.onclick = function (e) {
    var bo = e.target.closest('[data-sdbo]');
    if (bo) {
      if (e.stopPropagation) e.stopPropagation();
      var kb = bo.getAttribute('data-sdbo');
      return confirmSheet('Bỏ bản nháp này?', 'Bỏ rồi không lấy lại được.', 'Bỏ bản nháp', true)
        .then(function (ok) { if (ok) { sdXoa(kb); sdVeThe(); } });
    }
    var mo = e.target.closest('[data-sdmo]');
    if (mo) return sdMoLai(mo.getAttribute('data-sdmo'));
  };
  body.insertBefore(the, body.firstChild);
}
function sdMoLai(k) {
  var r = sdDoc(k);
  if (!r) { toast('Bản nháp này không còn nữa'); return sdVeThe(); }
  var cfg = SD_MAN[r.loai], boc = SD_BOC[r.man];
  if (!cfg || !boc) return toast('Màn này không mở lại được bản nháp');
  SD.moNgay = { loai: r.loai, dk: k };
  var args = r.args || [];
  if (cfg.laHop) return boc.apply(null, args);
  if (cfg.mo) return cfg.mo(boc, args, r);
  if (!args.length) return go(boc);
  return go(function () { return boc.apply(null, args); });
}

/* ---- boc khung app, MOT lan ---- */
/* Mã lần gửi (chong_gui_hai.py): giữ nguyên khi chưa biết máy chủ đã ghi chưa (rớt mạng, máy chủ
   quá tải), kể cả sau khi tải lại trang; bỏ khi máy chủ đã trả lời rõ, dù được hay bị từ chối. */
var SD_GUI = {
  'vagabond.xuat_kho.luu_xuat_huy': '', 'vagabond.xuat_kho.luu_dieu_chuyen': '', 'vagabond.xuat_noi_bo.luu': '',
  'vagabond.tra_ncc.luu': 'phieu', 'vagabond.nhan_hang.tao_phieu': 'don', 'vagabond.tiec.xuat_nvl': 'hop_dong'
};
var SD_GUI_NHO = {};
/* Cửa có bước xem trước theo tồn kho: giữ cả nội dung lần gửi chưa rõ kết quả, để bấm lại gửi đúng y nội dung đó. */
var SD_GUI_GIU = { 'vagabond.xuat_kho.luu_xuat_huy': 1 };
function sdKhoaGui(m, a) { return 'vgbMaGui:' + sdNguoi() + ':' + m + ':' + (SD_GUI[m] && a ? a[SD_GUI[m]] || '' : ''); }
function sdDocGui(k) {
  var ls = sdKho(), r = SD_GUI_NHO[k];
  if (!r && ls) { try { r = JSON.parse(ls.getItem(k) || 'null'); } catch (e) { r = null; } }
  return r && r.luc > Date.now() - 864e5 ? r : null;
}
/* Nội dung lần gửi trước chưa biết máy chủ đã ghi chưa; null khi không có. */
function sdGuiDo(m, a) { var r = sdDocGui(sdKhoaGui(m, a)); return (r && r.nd) || null; }
function sdMaGui(m, a) {
  if (!Object.prototype.hasOwnProperty.call(SD_GUI, m)) return null;
  var k = sdKhoaGui(m, a), ls = sdKho(), r = sdDocGui(k);
  if (!r) {
    var b = '';
    try { var u = new Uint8Array(12); crypto.getRandomValues(u); for (var i = 0; i < 12; i++) b += (u[i] + 256).toString(16).slice(1); }
    catch (e2) { b = Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2); }
    r = { ma: 'g' + Date.now().toString(36) + '-' + b, luc: Date.now() };
  }
  if (SD_GUI_GIU[m]) { r.nd = {}; sdGan(r.nd, a); }
  SD_GUI_NHO[k] = r;
  try { if (ls) ls.setItem(k, JSON.stringify(r)); } catch (e3) { }
  return { k: k, ma: r.ma };
}
function sdBoMaGui(g) { delete SD_GUI_NHO[g.k]; sdXoa(g.k); }

var sdApiGoc = api;
api = async function (method, args) {
  var dk = SD.dk, loai = SD.loai, gui = sdMaGui(method, args), kq;
  if (!gui) kq = await sdApiGoc(method, args);
  else {
    var kem = {}; sdGan(kem, args); kem.ma_gui = gui.ma;
    try { kq = await sdApiGoc(method, kem); }
    catch (e) { if (e && e.status >= 400 && e.status < 500) sdBoMaGui(gui); throw e; }
    sdBoMaGui(gui);
  }
  try { if (dk && sdLaLuu(loai, method, args) && sdDaTaoPhieu(kq) && !(SD_MAN[loai].chuaLuu && SD_MAN[loai].chuaLuu(kq))) sdDaLuu(dk); } catch (e) { }
  return kq;
};

var sdFrameGoc = frame;
frame = function (title, bodyHtml, opt) {
  var top = sdDinh();
  if (SD.roi && S.stack.indexOf(SD.roi.fn) < 0) SD.roi = null;
  if (SD.dk && !SD.laHop && top !== SD.fn) {
    /* Roi man dang soan. Con thay doi chua ghi thi ghi not TRUOC khi khung
       moi xoa man cu. Man cu con trong chong (man con nhu chon khach) thi
       nho lai de quay ve dang ky tiep, khong hoi lai. */
    if (SD.hen) sdLuuNgay(true);
    SD.roi = (S.stack.indexOf(SD.fn) >= 0)
      ? { loai: SD.loai, dk: SD.dk, fn: SD.fn, nen: SD.nen, ma: SD.ma, daGhi: SD.daGhi, oCu: SD.oCu }
      : null;
    sdThoi();
  }
  var r = sdFrameGoc(title, bodyHtml, opt);
  if (SD.dk && !SD.laHop && sdDinh() === SD.fn) sdHen();
  return r;
};

var sdGomGoc = vgbGomNhom;
vgbGomNhom = function () {
  var r = sdGomGoc.apply(this, arguments);
  try { sdVeThe(); } catch (e) { }
  return r;
};

document.addEventListener('input', function () { if (SD.dk) sdHen(); }, true);
document.addEventListener('change', function () { if (SD.dk) sdHen(); }, true);
/* Bam: ghi not phan dang cho TRUOC khi nut chay (nut dong hop, nut lui xoa
   mat o nhap), roi hen ghi lai sau khi nut da doi trang thai. */
document.addEventListener('click', function () { if (!SD.dk) return; if (SD.hen) sdLuuNgay(); sdHen(); }, true);
window.addEventListener('pagehide', function () { sdLuuNgay(); });
window.addEventListener('beforeunload', function () { sdLuuNgay(); });
document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') sdLuuNgay(); });

/* ---- danh sach man lap phieu ----
   Moi dong: ten hien thi, doc/dat trang thai, ham may chu luu thanh cong.
   Them man lap phieu moi thi them mot dong o day; ca kiem
   thu_ban_soan_do_533.py doi chieu danh sach nay voi cac man lap phieu. */
function sdChon(o, cac) { var r = {}; cac.forEach(function (k) { if (o && Object.prototype.hasOwnProperty.call(o, k)) r[k] = o[k]; }); return r; }
function sdGan(o, v) { if (o && v) Object.keys(v).forEach(function (k) { o[k] = v[k]; }); }
/* Tieu de tren the: uu tien chu dang go (so lieu o, khoa '#id'), roi toi
   truong trong trang thai. */
function sdTieuDe() {
  var cac = Array.prototype.slice.call(arguments);
  return function (v, o) {
    for (var i = 0; i < cac.length; i++) {
      var k = cac[i], x = (k.charAt(0) === '#') ? (o && o[k]) : (v && v[k]);
      if (x && typeof x === 'string' && x.trim()) return x.trim();
    }
    return '';
  };
}
function sdKhai(loai, man, cfg) { SD_MAN[loai] = cfg; cfg.man = man; }

sdKhai('bao_gia', 'scrBgSua', {
  ten: 'Báo giá', lay: function () { return bgTay; },
  dat: function (v) { bgTay = v; bgMoRong = {}; },
  ma: function (a) { return a[0] || (bgTay && bgTay.name) || ''; },
  tieuDe: sdTieuDe('#bgf_ten', '#bgf_ten_khach', 'ten', 'ten_khach'), luu: ['vagabond.bao_gia.luu']
});
sdKhai('don_bao_gia', 'scrDonBaoGia', {
  ten: 'Đơn mua từ báo giá', khongO: 1, lay: function () { return BGM && BGM.d ? { ma: BGM.ma, tep: BGM.tep, tt: BGM.tt, d: BGM.d, brief: BGM.brief || '', san: BGM.san || 0, soan: BGM.soan || null } : null; },
  dat: function (v) { BGM = v; }, ma: function () { return (BGM && BGM.ma) || ''; },
  tieuDe: function (v) { return v && v.d ? (v.d.ten_ncc || v.d.ncc_viet || '') + ' · ' + v.d.mon.length + ' món' : ''; },
  luu: ['vagabond.bao_gia_mua.luu']
});
/* Cuốc xe đặt ở app của hãng (v1360): ảnh đã nằm trên máy chủ nên bản nháp giữ được cả ảnh. */
sdKhai('cuoc_xe', 'scrVdCuoc', {
  ten: 'Cuốc xe', khongO: 1,
  lay: function () { if (!vdCx) return null; var o = {}; sdGan(o, vdCx); delete o.dl; delete o.sua; delete o.nhap; delete o.doiLink; delete o.dangLay; return o; },
  coSan: function () { var v = vdCxVua; vdCxVua = null; return v; },
  dat: function (v) { v.sua = 1; v.nhap = 1; v.thay = v.thay || {}; vdCx = v; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: function (v) { return v ? [v.kenh, v.ma, (v.don || []).length + ' đơn'].filter(Boolean).join(' · ') : ''; },
  luu: ['vagabond.cuoc_ngoai.luu'], chuaLuu: function (kq) { return !!(kq && (kq.hoi || kq.xung_dot)); }
});
sdKhai('thu_vien_bg', 'scrTvSua', {
  ten: 'Mục thư viện báo giá', lay: function () { return tvTay; },
  dat: function (v) { tvTay = v; }, ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('ten_vi', 'ten_en'), luu: ['vagabond.bao_gia.tv_luu']
});
sdKhai('phieu_kho', 'scrStep1', {
  ten: 'Phiếu yêu cầu',
  lay: function () { if (!S.draft) return null; var o = {}; sdGan(o, S.draft); delete o.T; return o; },
  dat: function (v) { v.T = typeOf(v.type); v.items = v.items || []; v.photos = v.photos || []; S.draft = v; },
  ma: function () { return (S.draft && S.draft.type) || ''; },
  tieuDe: function (v) { return v ? (typeOf(v.type).title + ' · ' + (v.items || []).length + ' món') : ''; },
  mo: function (boc) { go(boc); },
  /* v1035 Codex #997: phiếu mua có thể tách trước một phiếu xin chuyển. Chỉ phiếu ĐÚNG LOẠI đang soạn mới là đã lưu xong. */
  luu: [function (m, a) { return sdChen('Material Request')(m, a) && (!S.draft || a.doc.material_request_type === S.draft.type); }]
});
sdKhai('xuat_huy', 'scrXkHuyNew', {
  ten: 'Phiếu xuất huỷ', lay: function () { return sdChon(XK, ['gio', 'kho', 'lyDo', 'ghiChu', 'anh', 'giay']); },
  dat: function (v) { sdGan(XK, v); }, tieuDe: function (v) { return v ? (v.gio || []).length + ' món' : ''; },
  luu: ['vagabond.xuat_kho.luu_xuat_huy']
});
sdKhai('dieu_chuyen', 'scrXkCkNew', {
  ten: 'Phiếu điều chuyển', lay: function () { return sdChon(XK, ['gio', 'kho', 'khoNhan', 'ghiChu', 'yc', 'ycCh', 'ngayYc']); },
  dat: function (v) { sdGan(XK, v); }, tieuDe: function (v) { return v ? (v.gio || []).length + ' món' : ''; },
  luu: ['vagabond.xuat_kho.luu_dieu_chuyen']
});
sdKhai('mua_phat_sinh', 'scrRndNew', {
  ten: 'Phiếu mua hàng phát sinh', lay: function () { return rnd.newf; }, dat: function (v) { rnd.newf = v; },
  tieuDe: sdTieuDe('muc_dich'), luu: [sdChen('RnD Purchase Request')]
});
sdKhai('don_tay', 'scrDsNhapTay', {
  ten: 'Đơn nhập tay', lay: function () { return dsTay; }, dat: function (v) { dsTay = v; },
  tieuDe: sdTieuDe('ten', 'ma', 'nguon'), luu: ['vagabond.ban_hang.tao_don_tay']
});
sdKhai('hop_dong', 'scrHdTao', {
  ten: 'Hợp đồng', lay: function () { return hdTay; }, dat: function (v) { hdTay = v; },
  tieuDe: sdTieuDe('ten', 'so'), luu: ['vagabond.hop_dong.tao']
});
sdKhai('hd_dieu_chinh', 'scrHdSuaSoLieu', {
  ten: 'Điều chỉnh hợp đồng', lay: function () { return hdSua; }, dat: function (v) { hdSua = v; },
  ma: function () { return (hdSua && hdSua.name) || ''; }, tieuDe: sdTieuDe('name'),
  luu: ['vagabond.hop_dong_dieu_chinh.cap_nhat_so_lieu']
});
sdKhai('hd_ghi_so', 'scrHdGhiSo', {
  ten: 'Ghi sổ hợp đồng', lay: function () { return hdGsDong === null ? null : { dong: hdGsDong, kieu: hdGsKieu }; },
  dat: function (v) { hdGsDong = v.dong || null; hdGsKieu = v.kieu || hdGsKieu; },
  ma: function (a) { return a[0] || ''; }, luu: ['vagabond.hop_dong_hoa_don.ghi_so']
});
sdKhai('van_don', 'scrVdTao', {
  ten: 'Vận đơn', lay: function () { return vdTay; }, dat: function (v) { vdTay = v; },
  tieuDe: sdTieuDe('ma', 'khach'), luu: ['vagabond.van_don.tao_van_don']
});
sdKhai('chi_phi_xe', 'scrVdChiPhi', {
  ten: 'Chi phí xăng xe', lay: function () { return cpTay; }, dat: function (v) { cpTay = v; },
  tieuDe: sdTieuDe('loai'), luu: ['vagabond.van_don.tao_chi_phi']
});
sdKhai('khuon_ds', 'scrKgTao', {
  ten: 'Chứng từ mới', lay: function () { return kgForm; }, dat: function (v) { kgForm = v; },
  ma: function () { return (kgForm && kgForm.ma) || ''; }, tieuDe: sdTieuDe('nhan'),
  luu: ['vagabond.khung.ds.tao_moi']
});
sdKhai('nha_cung_cap', 'scrNccTao', {
  ten: 'Nhà cung cấp mới', lay: function () { return nccF; }, dat: function (v) { nccF = v; },
  tieuDe: sdTieuDe('ten', 'supplier_name'), luu: ['vagabond.nha_cung_cap.tao']
});
sdKhai('de_nghi_chi', 'scrDeNghiChi', {
  ten: 'Đề nghị chi', lay: function () { return dncForm; }, dat: function (v) { dncForm = v; },
  tieuDe: sdTieuDe('dien_giai'), luu: ['vagabond.de_nghi_chi.tao']
});
sdKhai('ho_so_tt', 'scrHoSoTTTao', {
  ten: 'Hồ sơ thanh toán',
  lay: function () {
    return { ncc: hsTaoNcc, chon: hsTaoChon, ghi: hsTaoGhiChu, loai: hsTaoLoai, ung: hsTaoNguoiUng,
      tk: hsTkHoan, tkCua: hsTkCua, phieu: hsPhieuCua, hdTu: hsHdTu, gd: hsGdCua };
  },
  dat: function (v) {
    hsTaoNcc = v.ncc || ''; hsTaoChon = v.chon || {}; hsTaoGhiChu = v.ghi || ''; hsTaoLoai = v.loai || hsTaoLoai;
    hsTaoNguoiUng = v.ung || ''; hsTkHoan = v.tk || ''; hsTkCua = v.tkCua || ''; hsPhieuCua = v.phieu || {}; hsHdTu = v.hdTu || '';
    /* v642 Codex #545 vòng 2: giao dịch sao kê đã nối vào từng hoá đơn; bản nháp cũ không có thì rỗng. */
    hsGdCua = (v.gd && typeof v.gd === 'object') ? v.gd : {};
  },
  tieuDe: sdTieuDe('ncc', 'ung', 'ghi'), luu: ['vagabond.ho_so_tt.tao']
});
sdKhai('hoan_ung', 'scrHoanUngTao', {
  ten: 'Hồ sơ hoàn ứng',
  lay: function () { return { nguoi: huNguoi, dong: huDong, ghi: huGhiChu, tamUng: huTamUng, tk: huTkHoan, gd: huGdChon }; },
  dat: function (v) {
    huNguoi = v.nguoi || ''; huDong = v.dong || []; huGhiChu = v.ghi || ''; huTamUng = v.tamUng || 0;
    huTkHoan = v.tk || ''; huGdChon = v.gd || {};
  },
  tieuDe: sdTieuDe('nguoi', 'ghi'), luu: ['vagabond.ho_so_tt.tao_hoan_ung']
});
sdKhai('chi_cong_ty', 'scrChiCongTyTao', {
  ten: 'Chi từ TK công ty',
  lay: function () {
    return { nguoi: huNguoi, tkChi: huTkChi, cpThue: huCpThue, veSau: huVeSau, chonHd: huChonHd, dong: huDong, ghi: huGhiChu };
  },
  dat: function (v) {
    huNguoi = v.nguoi || ''; huTkChi = v.tkChi || ''; huCpThue = v.cpThue || ''; huVeSau = v.veSau || 0;
    huChonHd = v.chonHd || {}; huDong = v.dong || []; huGhiChu = v.ghi || '';
  },
  tieuDe: sdTieuDe('nguoi', 'ghi'), luu: ['vagabond.ho_so_tt.tao', 'vagabond.ho_so_tt.tao_chi_cong_ty']
});
sdKhai('but_toan', 'scrBtLap', {
  /* v718: giữ cả dòng sao kê đang lập bút toán cho nó, mở lại bản nháp vẫn gắn đúng dòng. */
  ten: 'Bút toán', lay: function () { return { dong: btDong, mau: btMau, ngay: btNgay, dg: btDienGiai, sk: btTuSaoKe }; },
  dat: function (v) { btDong = v.dong || []; btMau = v.mau || null; btNgay = v.ngay || btNgay; btDienGiai = v.dg || ''; btTuSaoKe = v.sk || null; },
  tieuDe: sdTieuDe('dg'), luu: ['vagabond.but_toan.tao']
});
sdKhai('tra_truoc_erp', 'scrCntTruocErp', {
  /* v549 Codex #403: khoản đã trả trước khi lên ERP. Giữ cả mã lần trong bản
     nháp: tải lại trang vẫn gửi cùng mã, máy chủ không lập bút toán thứ hai. */
  ten: 'Khoản đã trả trước ERP',
  lay: function () { return cntTe ? { hoa_don: cntTe.hoa_don, maLan: cntTe.maLan, tep: tdkDs('cnttruoc') } : null; },
  dat: function (v) { cntTe = { hoa_don: v.hoa_don, maLan: v.maLan, tep: v.tep || [] }; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: function (v) { return v ? 'Hóa đơn ' + v.hoa_don : ''; },
  luu: ['vagabond.cong_no_ncc.lap_truoc_erp']
});
sdKhai('nop_quy', 'scrNopQuyTao', { ten: 'Phiếu nộp quỹ', phat: 1, luu: ['vagabond.nop_quy.tao'] });
sdKhai('nop_quy_sua', 'scrNopQuySua', {
  ten: 'Sửa phiếu nộp quỹ', phat: 1, ma: function () { return nqSuaMa || ''; }, luu: ['vagabond.nop_quy.sua']
});
sdKhai('cong_thuc', 'scrCongThucSua', {
  ten: 'Công thức', lay: function () { return ctE; }, dat: function (v) { ctE = v; },
  ma: function () { return ctE ? (ctE.bom || ('mon-' + ctE.ma)) : ''; }, tieuDe: sdTieuDe('ten', 'ma'),
  luu: ['vagabond.cong_thuc.tao_moi', 'vagabond.cong_thuc.sua_nhap', 'vagabond.cong_thuc.ghi_so']
});
sdKhai('tra_truoc', 'scrTraTruocTao', {
  ten: 'Thanh toán trước NCC',
  lay: function () { return { don: ttDon, ct: ttChiTiet, tien: ttSoTien, nguon: ttNguon, loaiCt: ttLoaiCt, tep: ttTep, ghi: ttGhiChu }; },
  dat: function (v) {
    ttDon = v.don || ''; ttChiTiet = v.ct || null; ttSoTien = v.tien || 0; ttNguon = v.nguon || '';
    ttLoaiCt = v.loaiCt || ''; ttTep = v.tep || []; ttGhiChu = v.ghi || '';
  },
  tieuDe: sdTieuDe('don', 'ghi'), luu: ['vagabond.tra_truoc.tao_phieu']
});
sdKhai('xuat_tiec', 'scrTiecXuat', {
  ten: 'Xuất nguyên liệu tiệc', lay: function () { return tcX; }, dat: function (v) { tcX = v; },
  ma: function () { return (tcX && tcX.hop_dong) || ''; }, tieuDe: sdTieuDe('ten'), luu: ['vagabond.tiec.xuat_nvl']
});
/* v930: form Đơn event (33). Màn vẽ thẳng từ evF, ô gõ ghi thẳng vào evF. */
sdKhai('don_event', 'scrEvSua', {
  ten: 'Đơn event', lay: function () { return evF; }, dat: function (v) { evF = v; },
  ma: function () { return (evF && evF.name) || ''; }, tieuDe: sdTieuDe('#evTen', 'ten', 'ma'), luu: ['vagabond.don_event.luu']
});
sdKhai('tang_qua', 'scrTqSua', {
  ten: 'Phiếu tặng quà', lay: function () { return tq.form; }, dat: function (v) { tq.form = v; },
  ma: function () { return (tq.form && (tq.form.name || tq.form.ma)) || ''; }, tieuDe: sdTieuDe('ten_khach', 'ten', 'name'),
  luu: ['vagabond.tang_qua.luu']
});
/* v715 (Codex #650 P1): màn Lên đơn tặng (mở từ nút trên thẻ hoặc Sao chép đơn tặng) cũng tự lưu bản nháp. */
sdKhai('tang_qua_len_don', 'scrTqLenDon', {
  ten: 'Lên đơn tặng', lay: function () { return tq.form; }, dat: function (v) { tq.form = v; },
  ma: function () { return (tq.form && (tq.form.name || tq.form.ma)) || ''; }, tieuDe: sdTieuDe('ten_khach', 'ten', 'name'),
  luu: ['vagabond.tang_qua.luu']
});
sdKhai('dot_tang_qua', 'scrTqLapDot', {
  ten: 'Đợt tặng quà', lay: function () { return tqd.form; }, dat: function (v) { tqd.form = v; },
  ma: function () { return (tqd.form && tqd.form.name) || ''; }, tieuDe: sdTieuDe('ten_dot', 'ten', 'name'),
  luu: ['vagabond.tang_qua.luu_dot']
});
sdKhai('bien_nhan_tien', 'scrBntTao', { ten: 'Biên nhận nộp tiền', phat: 1, luu: ['vagabond.nop_quy.tao_theo_ngay'] });
sdKhai('kpi_tu_khai', 'scrKPITuKhai', { ten: 'Phiếu tự khai KPI', phat: 1, luu: ['vagabond.kpi.tu_khai'] });
sdKhai('xuat_noi_bo', 'scrXkNbNew', {
  ten: 'Phiếu xuất dùng nội bộ', lay: function () { return sdChon(XKT.nb, ['gio', 'kho', 'mucDich', 'boPhan', 'ghiChu', 'anh']); },
  dat: function (v) { sdGan(XKT.nb, v); }, tieuDe: function (v) { return v ? (v.gio || []).length + ' món' : ''; },
  luu: ['vagabond.xuat_noi_bo.luu']
});
sdKhai('tra_ncc', 'scrXkTraNew', {
  ten: 'Phiếu trả hàng NCC',
  lay: function () { return sdChon(XKT.tra, ['ncc', 'tenNcc', 'phieu', 'tenPhieu', 'lyDo', 'ghiChu', 'anh', 'dong']); },
  dat: function (v) { sdGan(XKT.tra, v); }, tieuDe: sdTieuDe('tenNcc', 'ncc'), luu: ['vagabond.tra_ncc.luu']
});
sdKhai('chot_kho_diem', 'scrXkPvNew', {
  ten: 'Chốt kho điểm bán', lay: function () { return { st: sdChon(XPV.st, ['kho', 'boPhan', 'ghiChu']), con: XPV.con }; },
  dat: function (v) { sdGan(XPV.st, v.st); XPV.con = v.con || {}; }, luu: ['vagabond.xuat_phuc_vu_ban.luu']
});
sdKhai('nhap_kho', 'scrRecvDoc', {
  ten: 'Nhập kho theo phiếu',
  lay: function () {
    if (!rcvD) return null;
    return { anh1: rcvD.anh1, anh2: rcvD.anh2, scan: rcvD.scan, tat: rcvD.tat || {}, moi: rcvD.moi || {}, vuong: rcvD.vuong, vuong_ghi: rcvD.vuong_ghi,
      lines: (rcvD.lines || []).map(function (x) { return { row: x.row, got: x.got, hsd: x.hsd, ok: x.ok, pg: x.pg, pgHien: x.pgHien }; }) };
  },
  ghep: function (moi, v) {
    moi = sdGhepDong(moi, v, 'row');
    /* v838: nhan gop nhieu phieu, giu lua chon "Khong ve lan nay" cua tung phieu. */
    if (moi && v && v.tat && typeof v.tat === 'object') moi.tat = v.tat;
    /* Codex #807: tep vua tai trong chuyen gop (gan cho moi phieu). */
    if (moi && v && v.moi && typeof v.moi === 'object') moi.moi = v.moi;
    return moi;
  },
  /* v838: man nhan ca chuyen nhieu phieu (args[0] la danh sach ten): khoa
     ban nhap ghep ten cac phieu theo thu tu da xep. */
  ma: function (a) { var x = a[0]; return Array.isArray(x) ? x.slice().sort().join('+') : (x || ''); },
  tieuDe: function () { return ''; }, luu: ['vagabond.nhan_hang.ghi_phieu_nhap', 'vagabond.nhan_hang.ghi_nhieu_phieu']
});
sdKhai('nhan_hang', 'scrNhpDon', {
  ten: 'Nhận hàng theo đơn mua',
  lay: function () {
    if (!nhpD) return null;
    return { anh1: nhpD.anh1, anh2: nhpD.anh2, scan: nhpD.scan, vuong: nhpD.vuong, vuong_ghi: nhpD.vuong_ghi,
      lines: (nhpD.lines || []).map(function (x) { return { dong: x.dong, got: x.got, hsd: x.hsd, ok: x.ok, pg: x.pg, pgHien: x.pgHien }; }) };
  },
  ghep: function (moi, v) { return sdGhepDong(moi, v, 'dong'); },
  ma: function (a) { return a[0] || ''; }, luu: ['vagabond.nhan_hang.tao_phieu']
});
sdKhai('gia_thu', 'gvtManPhieu', {
  /* v600 Codex #486: phieu tinh gia thu mon R&D. Mo lai tu ban nhap thi bo
     ket qua cu (pk) de man tinh lai o may chu theo gia hom nay. */
  ten: 'Phiếu tính giá thử', lay: function () { return GVT.p; },
  dat: function (v) { GVT.p = v; GVT.pk = null; GVT.pkDong = null; GVT.loiTinh = null; GVT.lan++; },
  ma: function () { return (GVT.p && GVT.p.name) || ''; }, tieuDe: sdTieuDe('#gvtpTen', 'ten_mon'),
  luu: ['vagabond.gia_von_tam.luu_thu', 'vagabond.gia_von_tam.bo_thu']
});
sdKhai('nap_tra_truoc', 'scrSoDuNap', {
  /* v607 Codex #493 vong 3: phieu nap so du tra truoc cua khach. Giu ca ma lan
     gui (ma_lan) trong ban nhap: tai lai trang roi bam Luu van gui cung ma,
     may chu tra lai dung phieu da lap, khong lap phieu thu hai. */
  ten: 'Phiếu nạp trả trước', lay: function () { return sdtNap; }, dat: function (v) { sdtNap = v; },
  tieuDe: function (v) {
    return v && v.khach ? 'Nạp cho ' + (v.khach.ten || v.khach.ma) + (v.so_tien ? ', ' + money(v.so_tien) + ' đ' : '') : '';
  },
  luu: ['vagabond.tra_truoc_khach.tao_phieu_nap']
});
sdKhai('hoan_coc', 'scrHoanCoc', {
  /* v851: yêu cầu hoàn cọc vào TK cá nhân Giám đốc. Giữ mã lần gửi (ma_lan) như phiếu nạp:
     bấm lại sau khi mất phản hồi thì máy chủ trả đúng phiếu đã lập. */
  ten: 'Yêu cầu hoàn cọc', lay: function () { return hcForm; }, dat: function (v) { hcForm = v; },
  tieuDe: function (v) {
    return v && v.khach ? 'Hoàn cọc ' + (v.khach.ten || v.khach.ma) + (v.so_tien ? ', ' + money(v.so_tien) + ' đ' : '') : '';
  },
  luu: ['vagabond.hoan_coc.tao']
});
/* v728 Codex #670: ghi tiền khách trả trước từ dòng sao kê. Giữ dòng sao kê, khách, phiếu thanh toán
   hợp đồng đã chọn; gợi ý phiếu đọc lại từ máy chủ. Ảnh chuyển khoản chưa gửi không lưu (luật chung). */
sdKhai('sao_ke_tra_truoc', 'scrSaoKeChoTraTruoc', {
  ten: 'Tiền khách trả trước từ sao kê',
  lay: function () { return skcTt ? { r: skcTt.r, khach: skcTt.khach, anh: skcTt.anh, phieu: skcTt.phieu } : null; },
  dat: function (v) { skcTt = { r: v.r, khach: v.khach || null, anh: v.anh || [], phieu: v.phieu || '' }; },
  ma: function () { return (skcTt && skcTt.r && skcTt.r.name) || ''; },
  tieuDe: function (v) {
    return v && v.r ? (v.khach ? (v.khach.ten || v.khach.ma) + ' · ' : '') + money(v.r.tien) + ' đ' : '';
  },
  luu: ['vagabond.sao_ke_duyet.ghi_tra_truoc']
});
sdKhai('khai_sx', 'scrMfgDeclare', {
  ten: 'Khai nguyên liệu sản xuất', lay: function () { return mfgD; }, dat: function (v) { mfgD = v; },
  ma: function () { return (mfgD && mfgD.code) || ''; }, tieuDe: sdTieuDe('name', 'code'),
  luu: [sdChen('Stock Entry')]
});
/* Form hoan tien ve lai bang cach dong hop cu mo hop moi, nen hop lay theo
   bien cua form chu khong giu phan tu cu. */
var SD_HOAN = {
  ghep: function (moi, v) {
    var r = moi || {};
    ['tien', 'muc', 'ly_do', 'dien_giai', 'ten_tk', 'so_tk', 'ngan_hang', 'sdt', 'ten_khach', 'anh'].forEach(function (k) {
      if (v && Object.prototype.hasOwnProperty.call(v, k)) r[k] = v[k];
    });
    return r;
  }
};
['hoan_tien:hoanMoForm:Hoàn tiền', 'hoan_du:hoanMoFormDu:Chuyển lại tiền dư', 'hoan_huy:hoanMoFormHuy:Hoàn tiền đơn huỷ'].forEach(function (x) {
  var p = x.split(':');
  sdKhai(p[0], p[1], {
    ten: p[2], laHop: 1, lay: function () { return htF; }, ghep: SD_HOAN.ghep,
    hop: function () { return htFHop ? htFHop.ov : null; }, dong: function () { htFDong(); },
    ma: function (a) { var d = a[0]; return (d && (d.name || d)) || ''; }, tieuDe: sdTieuDe('don', 'ten_khach'),
    luu: ['vagabond.hoan_tien.tao', 'vagabond.hoan_tien.tao_huy_nhap', 'vagabond.hoan_tien.tao_tien_du']
  });
});
sdKhai('don_huy_hoan', 'dhMo', {
  ten: 'Hoàn tiền đơn đã huỷ', laHop: 1, lay: function () { return dhF; },
  ghep: function (moi, v) {
    var r = moi || {};
    ['tien', 'ly_do', 'dien_giai', 'ten_tk', 'so_tk', 'ngan_hang', 'bang_chung'].forEach(function (k) {
      if (v && Object.prototype.hasOwnProperty.call(v, k)) r[k] = v[k];
    });
    return r;
  },
  hop: function () { return dhOv; }, dong: function () { dhDong(); },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('hien', 'ten'), luu: ['vagabond.don_huy.tao_hoan']
});
/* v614 Codex PR #505: chiến dịch CRM (58-crm.js, đứng sau 48 nên ghép bằng
   dat() chứ không móc sdGhep, xem crmCdGhepNhap). Chỉ lưu khi còn Nháp. */
sdKhai('chien_dich', 'scrCrmCd', {
  ten: 'Chiến dịch', lay: function () { return crmCdNhap(); }, dat: function (v) { crmCdKhoiPhuc = v; },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('ten'), luu: ['vagabond.crm.luu_chien_dich']
});
/* v964 Mẫu tin Zalo (58, sau 48): ghép bằng dat() vào mzKhoiPhuc, xem scrMauZaloSoan. */
sdKhai('mau_zalo', 'scrMauZaloSoan', {
  ten: 'Mẫu tin Zalo', khongO: 1, lay: function () { return mzNhap(); }, dat: function (v) { mzKhoiPhuc = v; },
  ma: function (a) { return a[0] || ''; }, tieuDe: function (v) { return (v && v.mau && (v.mau.ten_mau || v.mau.tieu_de)) || ''; },
  luu: ['vagabond.mau_zalo.luu_ban']
});
/* v646 Codex 549: màn Gom yêu cầu mua (70, sau 48), ghép bằng dat() vào
   gmKhoiPhuc. Chỉ giữ số thu mua đã sửa (khongO): số máy điền sẵn đổi theo
   phiếu xin mới, điền lại số cũ vào ô là sai. Chốt một nhóm chỉ tính là xong
   bản nháp khi không còn món đã sửa ở nhóm khác. */
sdKhai('gom_mua', 'scrGomMua', {
  ten: 'Gom yêu cầu mua', khongO: 1, lay: function () { return GM.d ? { sua: gmGiuSua(GM.sua, GM.d), hang: gmGiuSua(GM.hang, GM.d), dan: gmGiuSua(GM.dan, GM.d), dvm: gmGiuSua(GM.dvm, GM.d), trung: gmGiuSua(GM.trung, GM.d) } : null; },
  dat: function (v) { gmKhoiPhucTrung = (v && v.trung) || null; gmKhoiPhucDvm = (v && v.dvm) || null; gmKhoiPhuc = (v && v.sua) || null; gmKhoiPhucHang = (v && v.hang) || null; gmKhoiPhucDan = (v && v.dan) || null; },
  tieuDe: function (v) {
    var n = v && v.sua ? Object.keys(v.sua).length : 0, k = v && v.hang ? Object.keys(v.hang).length : 0;
    var c = v && v.dan ? Object.keys(v.dan).length : 0;
    return [n ? n + ' món đã sửa số mua' : '', k ? k + ' món đã đổi hãng' : '', c ? c + ' món đã sửa lời dặn' : ''].filter(Boolean).join(', ');
  },
  luu: [function (m, a) { return m === 'vagabond.gom_mua.chot' && !gmConSuaKhac(a); }]
});
/* v859 Kế hoạch mua hàng (70, sau 48): chỉ giữ số mua đã sửa của đúng mùa,
   ghép bằng dat() vào khmKhoiPhuc. Tạo yêu cầu mua xong là hết nháp. */
sdKhai('ke_hoach_mua', 'scrKeHoachMua', {
  ten: 'Kế hoạch mua hàng', khongO: 1,
  lay: function () { var s = KHM.d ? khmGiuSua(KHM.sua, KHM.d) : {}; return Object.keys(s).length ? { mua: KHM.mua, sua: s } : null; },
  dat: function (v) { khmKhoiPhuc = (v && v.sua) ? v : null; },
  tieuDe: function (v) { var n = v && v.sua ? Object.keys(v.sua).length : 0; return n ? n + ' nguyên liệu đã sửa số mua' : ''; },
  luu: ['vagabond.ke_hoach_mua.tao_yeu_cau_mua']
});
/* v653 Dự chi công nợ (71, sau 48): chỉ giữ số trả, ghi chú, hẹn đợt Uyên
   đã sửa mà chưa bấm Lưu, theo đúng mã đợt. Lưu (du_chi.luu) là xong nháp. */
sdKhai('du_chi', 'scrDuChiXem', {
  ten: 'Dự chi công nợ', khongO: 1,
  lay: function () { return DCN.d && DCN.d.trang_thai === 'Nhap' && Object.keys(DCN.sua).length ? { ma: DCN.d.ma, sua: dcnGiuSua(DCN.sua, DCN.d) } : null; },
  dat: function (v) { dcnKhoiPhuc = v || null; if (v && v.ma) DCN.ma = v.ma; },
  ma: function () { return DCN.ma || ''; },
  tieuDe: function (v) { var n = v && v.sua ? Object.keys(v.sua).length : 0; return n ? n + ' hoá đơn đã sửa số trả' : ''; },
  luu: ['vagabond.du_chi.luu']
});
/* v654 Codex #561: form Thêm, Sửa dự chi và Lịch chi hằng tháng (71, sau 48).
   Chữ trong ô đi theo số liệu ô; nhà cung cấp đã chọn, hoá đơn, mã dự chi nằm
   trong LDC.form và LDC.lichForm. Sửa một dự chi có sẵn: dat() để vào
   ldcKhoiPhuc, màn đọc máy chủ xong mới ghép (không móc sdGhep). Lưu thành công
   (luu_muc, luu_lich) là xong nháp. Bản nháp chỉ nằm trên máy, không tạo gì trên
   máy chủ. */
sdKhai('du_chi_tay', 'scrDuChiThem', {
  ten: 'Dự chi', lay: function () { var f = LDC.form; return (f && (!f.trang_thai || f.trang_thai === 'Nhap')) ? f : null; },
  dat: function (v) { if (v && v.name) { ldcKhoiPhuc = v; LDC.form = null; } else { ldcKhoiPhuc = null; LDC.form = v || null; } },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('#ldcND', 'noi_dung'), luu: ['vagabond.lich_du_chi.luu_muc', 'vagabond.lich_du_chi.xoa_muc']
});
sdKhai('lich_chi', 'scrLichChi', {
  ten: 'Lịch chi hằng tháng', lay: function () { return LDC.lichForm || null; }, dat: function (v) { LDC.lichForm = v || null; },
  ma: function () { return (LDC.lichForm && LDC.lichForm.name) || ''; }, tieuDe: sdTieuDe('#lcND', 'noi_dung'),
  luu: ['vagabond.lich_du_chi.luu_lich']
});
/* v656: Phiếu đề xuất công thức (72, sau 48). Cả phiếu nằm trong DX.f (tên
   bánh, size, dòng, gram, công thức con); dat() để vào dxKhoiPhuc, màn tự ghép
   lúc dựng. Chỉ giữ nháp khi phiếu còn sửa được (Nháp, Trả lại bếp). Lưu nháp
   hay Gửi Kế toán thành công là xong nháp trên máy. */
sdKhai('de_xuat_ct', 'scrDxSua', {
  ten: 'Phiếu đề xuất công thức',
  lay: function () { var f = DX.f; return (f && f.quyen && f.quyen.sua && (f.trang_thai === 'Nháp' || f.trang_thai === 'Trả lại bếp')) ? f : null; },
  dat: function (v) { dxKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || (DX.f && DX.f.bom_goc ? 'dc:' + DX.f.bom_goc : ''); },
  tieuDe: sdTieuDe('#dxTen', 'ten_banh'),
  luu: ['vagabond.de_xuat_cong_thuc.luu', 'vagabond.de_xuat_cong_thuc.gui']
});
/* v732: Đề xuất món mới (96-de-xuat-mon.js, sau 48). Phiếu nằm ở DXM.f; dat() để
   vào dxmKhoiPhuc, màn tự ghép lúc dựng. Chỉ giữ nháp khi phiếu còn sửa được (mới,
   hoặc bị Trả lại). Gửi Kế toán thành công là xong nháp trên máy. */
sdKhai('de_xuat_mon', 'scrDxmPhieu', {
  ten: 'Đề xuất món mới',
  lay: function () { var f = DXM.f; return (f && f.quyen && f.quyen.sua) ? f : null; },
  dat: function (v) { dxmKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('#dxmTen', 'ten_mon'),
  luu: ['vagabond.de_xuat_mon.gui']
});
/* v949: Brief thiết kế (75-bai-dang.js, sau 48). Form nằm ở BRF.f (ô chữ, tệp mẫu đã tải lên, khoá lượt gửi);
   dat() để vào brfKhoiPhuc, màn tự ghép lúc dựng. Gửi hay lưu thành công là xong nháp trên máy. */
sdKhai('brief', 'scrBrfSoan', {
  ten: 'Brief thiết kế',
  lay: function () { return BRF.f || null; },
  dat: function (v) { brfKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('#brfTen', 'ten'),
  luu: ['vagabond.brief_thiet_ke.tao', 'vagabond.brief_thiet_ke.sua'],
  /* Codex #932: máy khác vừa đổi brief thì máy chủ trả xung_dot, chưa ghi gì: giữ bản nháp. */
  chuaLuu: function (kq) { return !!(kq && kq.xung_dot); }
});
/* v954: Kế hoạch marketing (75-bai-dang.js, sau 48). Form nằm ở KMK.f; dat() để vào kmkKhoiPhuc, màn tự ghép lúc dựng. */
sdKhai('ke_hoach_mkt', 'scrKmkSoan', {
  ten: 'Kế hoạch marketing',
  lay: function () { return KMK.f || null; },
  dat: function (v) { kmkKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('#kmkTen', 'ten'),
  luu: ['vagabond.ke_hoach_marketing.tao', 'vagabond.ke_hoach_marketing.sua'],
  chuaLuu: function (kq) { return !!(kq && kq.xung_dot); }
});
/* v956: Tìm khách sỉ (64-banh-si.js, sau 48). Form ở TKS.f; dat() để vào tksKhoiPhuc, màn tự ghép lúc dựng. */
sdKhai('tim_khach_si', 'scrTksSoan', {
  ten: 'Quán sỉ',
  lay: function () { return TKS.f || null; },
  dat: function (v) { tksKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('#tksTen', 'ten'),
  luu: ['vagabond.tim_khach_si.tao', 'vagabond.tim_khach_si.sua'],
  chuaLuu: function (kq) { return !!(kq && kq.xung_dot); }
});
/* v958: Giảm giá Food App (80-chi-phi-meta.js, sau 48). Giữ mức, ngày, ghi chú ở GGA.f; lãi và tồn không giữ, màn đọc
   lại từ máy chủ khi mở tiếp. Đợt đã sang bước khác (không sửa được nữa) thì bản nháp hết tác dụng, xoá luôn. */
sdKhai('giam_gia_app', 'scrGgaLap', {
  ten: 'Đợt giảm giá',
  lay: function () { return GGA.f ? ggaNhap(GGA.f) : null; },
  dat: function (v) { ggaKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; },
  tieuDe: sdTieuDe('ten'), khongO: 1,
  luu: ['vagabond.giam_gia_app.gui'],
  chuaLuu: function (kq) { return !!(kq && kq.xung_dot && kq.quyen && kq.quyen.sua); }
});
/* v838: khai máy và ghi nhật ký bảo trì (45-xuat-kho-them.js, đứng trước 48): ô đang gõ nằm ở
   TBI.f, TBI.g; màn ghép lại từ tbiKhoiPhuc, tbiGhiKhoiPhuc lúc dựng. Lưu thành công là xong nháp. */
sdKhai('thiet_bi', 'scrTbiSua', {
  ten: 'Khai máy', lay: function () { tbiDocMay(); return TBI.f; }, dat: function (v) { tbiKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('#tbiTen', 'ten_may'), luu: ['vagabond.bao_tri.luu_may']
});
/* v889 Codex #846: Bàn giao tài sản và Thu về Kho. Màn ghép lại từ tsKhoiPhuc, tsThuKhoiPhuc lúc dựng. */
function tsDocThu() { var t = TS.thu, o = document.getElementById('tsGcThu'); if (t && o) t.ghi_chu = o.value; }
sdKhai('ban_giao_ts', 'scrTsGiao', {
  ten: 'Bàn giao tài sản', lay: function () { tsDocGiao(); return TS.f; }, dat: function (v) { tsKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; }, tieuDe: function (v) { return v && v.ten_nv ? 'Giao cho ' + v.ten_nv : 'Bàn giao tài sản'; },
  luu: ['vagabond.tai_san_ban_giao.ban_giao']
});
sdKhai('thu_ve_ts', 'scrTsThu', {
  ten: 'Thu tài sản về Kho', lay: function () { tsDocThu(); return TS.thu; }, dat: function (v) { tsThuKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; }, tieuDe: function (v) { return v && v.r ? 'Thu từ ' + (v.r.ho_ten || '') : 'Thu về Kho'; },
  luu: ['vagabond.tai_san_ban_giao.thu_ve']
});
sdKhai('thiet_bi_hd', 'scrTbiHd', {
  ten: 'Sửa hướng dẫn máy', lay: function () { tbiDocHd(); return TBI.hd; }, dat: function (v) { tbiHdKhoiPhuc = v || null; },
  ma: function (a) { return a[0] || ''; }, tieuDe: function (v) { return v && v.ten ? 'Hướng dẫn ' + v.ten : 'Sửa hướng dẫn'; },
  luu: ['vagabond.bao_tri.luu_huong_dan']
});
sdKhai('bao_tri_ghi', 'scrTbiGhi', {
  ten: 'Ghi bảo trì máy', lay: function () { tbiDocGhi(); return TBI.g; }, dat: function (v) { tbiGhiKhoiPhuc = v || null; },
  ma: function (a) { return (a[0] || '') + ':' + (a[1] || ''); }, tieuDe: function (v) { return (v && v.loai) || 'Ghi bảo trì'; },
  luu: ['vagabond.bao_tri.ghi']
});
/* v622: hai màn lập phiếu của Tuyển dụng (60-tuyen-dung.js, đứng sau 48 nên
   ghép bằng dat() vào biến khôi phục, màn tự ghép lúc dựng trạng thái). */
/* v890 Codex #850: hồ sơ trừ tiền Meta (80-chi-phi-meta.js, đứng sau 48). Chỉ có ô ghi chú
   #qmtGc của Marketing, đi theo số liệu ô. Gửi duyệt thành công là xong nháp. */
sdKhai('meta_tru_the', 'qmtHoSo', {
  ten: 'Hồ sơ trừ tiền thẻ', phat: 1, ma: function (a) { return a[0] || ''; },
  tieuDe: function (v, o) { return (o && o['#qmtGc']) ? String(o['#qmtGc']).slice(0, 60) : 'Hồ sơ trừ tiền Meta'; },
  luu: ['vagabond.meta_tru_the.lap_ho_so']
});
sdKhai('vi_tri_tuyen', 'scrTdViTri', {
  ten: 'Vị trí tuyển dụng', phat: 1, lay: function () { return tdVtTay; }, dat: function (v) { tdVtKhoiPhuc = v; },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('tieu_de', '#tdTen'), luu: ['vagabond.tuyen_dung.luu_vi_tri']
});
/* v699: phiếu onboard (82-onboard.js, đứng sau 48): ô đang gõ nằm ở obTay, màn ghép
   lại từ obKhoiPhuc lúc dựng. Chỉ lưu nháp khi phiếu còn sửa được. */
sdKhai('onboard', 'scrObPhieu', {
  ten: 'Phiếu onboard', phat: 1, lay: function () { return obTay; }, dat: function (v) { obKhoiPhuc = v; },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('ho_ten'), luu: ['vagabond.onboard.luu']
});
/* v702 Codex #636: phiếu đánh giá thử việc (84-thu-viec.js, đứng sau 48): điểm và ô đang gõ
   nằm ở dgTay, màn ghép lại từ dgKhoiPhuc lúc dựng. Chỉ lưu nháp khi phiếu còn sửa được. */
/* v703: gửi yêu cầu nhân sự (lý do, giờ bổ sung). Mã bản nháp theo loại và ca. */
sdKhai('yeu_cau_ns', 'scrYc', {
  ten: 'Yêu cầu nhân sự', phat: 1, lay: function () { return ycTay; }, dat: function (v) { ycKhoiPhuc = v; },
  ma: function (a) { return (a[0] || '') + ':' + ((a[1] && a[1].ma) || ''); },
  tieuDe: function (v) { return v ? (YC_TEN[v.loai] || 'Yêu cầu') + (v.lich ? ' · ' + v.lich.ten_ngay : '') : ''; }, luu: ['vagabond.yeu_cau_ns.gui']
});
/* v794 Codex #744: đề xuất phiếu biến động nhân sự (ngày, lý do, lương). Mã bản nháp theo hồ sơ và loại. */
sdKhai('bien_dong', 'scrBdTao', {
  ten: 'Phiếu biến động nhân sự', phat: 1, lay: function () { if (!bdTay) return null; var o = Object.assign({}, bdTay); delete o._cu; return o; },
  dat: function (v) { bdKhoiPhuc = v; }, ma: function (a) { return (a[0] || '') + ':' + (a[2] || ''); },
  tieuDe: function (v) { return v ? (v.loai || '') + ' · ' + (v.ho_ten || '') : ''; }, luu: ['vagabond.bien_dong_ns.tao']
});
/* v1273: lập phiếu phạt. Mã bản nháp theo hồ sơ. */
sdKhai('phieu_phat', 'scrPpTao', {
  ten: 'Phiếu phạt', phat: 1, lay: function () { return ppTay; }, dat: function (v) { ppKhoiPhuc = v; },
  ma: function (a) { return (a[0] || {}).ho_so || ''; }, tieuDe: function (v) { return v ? (v.ho_ten || '') + (v.loi ? ' · ' + v.loi : '') : ''; }, luu: ['vagabond.phieu_phat_ns.tao']
});
sdKhai('thu_viec', 'scrDgtv', {
  ten: 'Đánh giá thử việc', phat: 1, lay: function () { return dgTay; }, dat: function (v) { dgKhoiPhuc = v; },
  ma: function (a) { return a[0] || a[1] || ''; }, tieuDe: sdTieuDe('ho_ten'), luu: ['vagabond.thu_viec.luu']
});
sdKhai('ho_so_ung_vien', 'scrTdThemHs', {
  ten: 'Hồ sơ ứng viên', phat: 1, lay: function () { return tdHsTay; }, dat: function (v) { tdHsKhoiPhuc = v; },
  ma: function () { return ''; }, tieuDe: sdTieuDe('ho_ten', '#tdHsTen'), luu: ['vagabond.tuyen_dung.them_ho_so']
});
/* v628 Codex #527 vòng 2: hai màn lập phiếu của Quỹ tiền mặt (62-quy-tien-mat.js,
   đứng sau 48). Trạng thái ngoài ô nhập (bảng đếm, lý do lệch, tài khoản nhận) nằm
   ở biến của màn và được đặt lại ở nút MỞ màn, không phải trong hàm màn, nên dat()
   ghi thẳng vào biến đó; ô ghi chú, số tiền, ngày, người nộp đi theo số liệu ô. */
sdKhai('kiem_quy', 'scrQuyKiem', {
  ten: 'Phiếu kiểm quỹ', phat: 1,
  lay: function () { return { dem: QTM_DEM, ly_do: QTM_LY_DO }; },
  dat: function (v) { QTM_DEM = (v && v.dem) || {}; QTM_LY_DO = (v && v.ly_do) || ''; },
  luu: ['vagabond.quy_tien_mat.kiem_quy']
});
/* v635 Codex #536 vòng 2: màn chốt số dư đầu quỹ đếm cả bảng mệnh giá, tải lại
   trang giữa chừng là mất. Bảng đếm nằm ở biến QTM_DEM (đặt lại ở nút mở màn); ô ghi
   chú đi theo số liệu ô. Chốt xong (chot_dau) thì xoá nháp. */
sdKhai('chot_dau_quy', 'scrQuyChotDau', {
  ten: 'Chốt số dư đầu quỹ', phat: 1,
  lay: function () { return { dem: QTM_DEM }; },
  dat: function (v) { QTM_DEM = (v && v.dem) || {}; },
  luu: ['vagabond.quy_tien_mat.chot_dau']
});
sdKhai('nop_ngan_hang', 'scrQuyNop', {
  ten: 'Phiếu nộp tiền mặt vào ngân hàng', phat: 1,
  lay: function () { return { tk: QTM_NOP.tk || '' }; },
  dat: function (v) { QTM_NOP = { tk: (v && v.tk) || '' }; },
  luu: ['vagabond.quy_tien_mat.nop_ngan_hang']
});
sdKhai('ctkm', 'kmSheetCtkm', {
  ten: 'Chương trình khuyến mãi', laHop: 1, lay: function () { return kmSua; },
  ghep: function (moi, v) { return v || moi; },
  ma: function (a) { return a[0] || ''; }, tieuDe: sdTieuDe('ten', 'name'), luu: ['vagabond.khuyen_mai.luu_ctkm']
});

/* Ghep so da dem cua ban nhap vao phieu vua doc lai tu may chu, theo MA DONG
   chu khong theo vi tri: phieu co the da doi tu luc luu nhap. */
function sdGhepDong(moi, v, khoa) {
  if (!moi || !v) return moi;
  ['anh1', 'anh2', 'scan'].forEach(function (k) { if (v[k]) moi[k] = v[k]; });
  /* v1013 (Codex #988): vấn đề Kho đã báo. Bản nháp cũ chưa có ô này thì giữ giá trị của màn. */
  if (Array.isArray(v.vuong)) { moi.vuong = v.vuong; moi.vuong_ghi = v.vuong_ghi || ''; }
  var m = {};
  (v.lines || []).forEach(function (x) { if (x && x[khoa] != null) m[x[khoa]] = x; });
  (moi.lines || []).forEach(function (x) {
    var c = m[x[khoa]]; if (!c) return;
    if (c.got != null) x.got = c.got;
    if (c.hsd != null) x.hsd = c.hsd;
    if (c.ok != null) x.ok = c.ok;
    if (c.pg != null) { x.pg = c.pg; x.pgHien = c.pgHien || ''; }
  });
  return moi;
}

/* Boc that. Ten ham giu nguyen nen go(scrBgSua), manSoan(), huManHienTai()...
   deu tro vao ban da boc vi chung doc ten luc chay, khong luc nap. */
scrBgSua = sdBoc('bao_gia', 'scrBgSua', scrBgSua);
scrTvSua = sdBoc('thu_vien_bg', 'scrTvSua', scrTvSua);
scrStep1 = sdBoc('phieu_kho', 'scrStep1', scrStep1);
scrStep2 = sdBoc('phieu_kho', 'scrStep2', scrStep2);
scrStep3 = sdBoc('phieu_kho', 'scrStep3', scrStep3);
scrStep4 = sdBoc('phieu_kho', 'scrStep4', scrStep4);
scrXkHuyNew = sdBoc('xuat_huy', 'scrXkHuyNew', scrXkHuyNew);
scrXkCkNew = sdBoc('dieu_chuyen', 'scrXkCkNew', scrXkCkNew);
scrRndNew = sdBoc('mua_phat_sinh', 'scrRndNew', scrRndNew);
scrDsNhapTay = sdBoc('don_tay', 'scrDsNhapTay', scrDsNhapTay);
scrHdTao = sdBoc('hop_dong', 'scrHdTao', scrHdTao);
scrHdSuaSoLieu = sdBoc('hd_dieu_chinh', 'scrHdSuaSoLieu', scrHdSuaSoLieu);
scrHdGhiSo = sdBoc('hd_ghi_so', 'scrHdGhiSo', scrHdGhiSo);
scrVdTao = sdBoc('van_don', 'scrVdTao', scrVdTao);
scrVdChiPhi = sdBoc('chi_phi_xe', 'scrVdChiPhi', scrVdChiPhi);
scrKgTao = sdBoc('khuon_ds', 'scrKgTao', scrKgTao);
scrNccTao = sdBoc('nha_cung_cap', 'scrNccTao', scrNccTao);
scrDeNghiChi = sdBoc('de_nghi_chi', 'scrDeNghiChi', scrDeNghiChi);
scrHoSoTTTao = sdBoc('ho_so_tt', 'scrHoSoTTTao', scrHoSoTTTao);
scrHoanUngTao = sdBoc('hoan_ung', 'scrHoanUngTao', scrHoanUngTao);
scrChiCongTyTao = sdBoc('chi_cong_ty', 'scrChiCongTyTao', scrChiCongTyTao);
scrBtLap = sdBoc('but_toan', 'scrBtLap', scrBtLap);
scrCntTruocErp = sdBoc('tra_truoc_erp', 'scrCntTruocErp', scrCntTruocErp);
scrNopQuyTao = sdBoc('nop_quy', 'scrNopQuyTao', scrNopQuyTao);
scrNopQuySua = sdBoc('nop_quy_sua', 'scrNopQuySua', scrNopQuySua);
scrCongThucSua = sdBoc('cong_thuc', 'scrCongThucSua', scrCongThucSua);
scrTraTruocTao = sdBoc('tra_truoc', 'scrTraTruocTao', scrTraTruocTao);
scrTiecXuat = sdBoc('xuat_tiec', 'scrTiecXuat', scrTiecXuat);
scrEvSua = sdBoc('don_event', 'scrEvSua', scrEvSua);
scrTqSua = sdBoc('tang_qua', 'scrTqSua', scrTqSua);
scrTqLenDon = sdBoc('tang_qua_len_don', 'scrTqLenDon', scrTqLenDon);
scrTqLapDot = sdBoc('dot_tang_qua', 'scrTqLapDot', scrTqLapDot);
scrBntTao = sdBoc('bien_nhan_tien', 'scrBntTao', scrBntTao);
scrKPITuKhai = sdBoc('kpi_tu_khai', 'scrKPITuKhai', scrKPITuKhai);
scrXkNbNew = sdBoc('xuat_noi_bo', 'scrXkNbNew', scrXkNbNew);
scrXkTraNew = sdBoc('tra_ncc', 'scrXkTraNew', scrXkTraNew);
scrXkPvNew = sdBoc('chot_kho_diem', 'scrXkPvNew', scrXkPvNew);
scrRecvDoc = sdBoc('nhap_kho', 'scrRecvDoc', scrRecvDoc);
scrNhpDon = sdBoc('nhan_hang', 'scrNhpDon', scrNhpDon);
scrMfgDeclare = sdBoc('khai_sx', 'scrMfgDeclare', scrMfgDeclare);
scrSaoKeChoTraTruoc = sdBoc('sao_ke_tra_truoc', 'scrSaoKeChoTraTruoc', scrSaoKeChoTraTruoc);
gvtManPhieu = sdBoc('gia_thu', 'gvtManPhieu', gvtManPhieu);
scrSoDuNap = sdBoc('nap_tra_truoc', 'scrSoDuNap', scrSoDuNap);
scrHoanCoc = sdBoc('hoan_coc', 'scrHoanCoc', scrHoanCoc);
scrCrmCd = sdBoc('chien_dich', 'scrCrmCd', scrCrmCd);
scrMauZaloSoan = sdBoc('mau_zalo', 'scrMauZaloSoan', scrMauZaloSoan);
scrTdViTri = sdBoc('vi_tri_tuyen', 'scrTdViTri', scrTdViTri);
scrTdThemHs = sdBoc('ho_so_ung_vien', 'scrTdThemHs', scrTdThemHs);
scrObPhieu = sdBoc('onboard', 'scrObPhieu', scrObPhieu);
scrDgtv = sdBoc('thu_viec', 'scrDgtv', scrDgtv);
scrYc = sdBoc('yeu_cau_ns', 'scrYc', scrYc);
scrBdTao = sdBoc('bien_dong', 'scrBdTao', scrBdTao);
/* Màn con của scrBienDong: lập phiếu phạt, bọc lưu nháp như phiếu biến động. */
scrPpTao = sdBoc('phieu_phat', 'scrPpTao', scrPpTao);
scrQuyKiem = sdBoc('kiem_quy', 'scrQuyKiem', scrQuyKiem);
scrQuyNop = sdBoc('nop_ngan_hang', 'scrQuyNop', scrQuyNop);
scrQuyChotDau = sdBoc('chot_dau_quy', 'scrQuyChotDau', scrQuyChotDau);
scrGomMua = sdBoc('gom_mua', 'scrGomMua', scrGomMua);
scrKeHoachMua = sdBoc('ke_hoach_mua', 'scrKeHoachMua', scrKeHoachMua);
scrDuChiXem = sdBoc('du_chi', 'scrDuChiXem', scrDuChiXem);
scrDuChiThem = sdBoc('du_chi_tay', 'scrDuChiThem', scrDuChiThem);
scrLichChi = sdBoc('lich_chi', 'scrLichChi', scrLichChi);
scrDxSua = sdBoc('de_xuat_ct', 'scrDxSua', scrDxSua);
scrDxmPhieu = sdBoc('de_xuat_mon', 'scrDxmPhieu', scrDxmPhieu);
scrBrfSoan = sdBoc('brief', 'scrBrfSoan', scrBrfSoan);
scrKmkSoan = sdBoc('ke_hoach_mkt', 'scrKmkSoan', scrKmkSoan);
scrTksSoan = sdBoc('tim_khach_si', 'scrTksSoan', scrTksSoan);
scrGgaLap = sdBoc('giam_gia_app', 'scrGgaLap', scrGgaLap);
scrTbiSua = sdBoc('thiet_bi', 'scrTbiSua', scrTbiSua);
scrTbiHd = sdBoc('thiet_bi_hd', 'scrTbiHd', scrTbiHd);
scrTbiGhi = sdBoc('bao_tri_ghi', 'scrTbiGhi', scrTbiGhi);
scrTsGiao = sdBoc('ban_giao_ts', 'scrTsGiao', scrTsGiao);
scrTsThu = sdBoc('thu_ve_ts', 'scrTsThu', scrTsThu);
qmtHoSo = sdBoc('meta_tru_the', 'qmtHoSo', qmtHoSo);
scrDonBaoGia = sdBoc('don_bao_gia', 'scrDonBaoGia', scrDonBaoGia);
scrVdCuoc = sdBoc('cuoc_xe', 'scrVdCuoc', scrVdCuoc);
hoanMoForm = sdBocHop('hoan_tien', 'hoanMoForm', hoanMoForm);
hoanMoFormDu = sdBocHop('hoan_du', 'hoanMoFormDu', hoanMoFormDu);
hoanMoFormHuy = sdBocHop('hoan_huy', 'hoanMoFormHuy', hoanMoFormHuy);
dhMo = sdBocHop('don_huy_hoan', 'dhMo', dhMo);
kmSheetCtkm = sdBocHop('ctkm', 'kmSheetCtkm', kmSheetCtkm);
