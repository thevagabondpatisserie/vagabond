/* Tro ly huong dan dung app: nut noi va khung hoi dap.
   ---------------------------------------------------
   Anh Viet chot 26/08/2026. Giai doan dau chi cap quan ly dung thu, tro ly
   chi giai thich cach dung app chu chua doc du lieu that cua tiem.

   VI SAO GAN VAO document.body CHU KHONG VAO #vgb
   `frame()` ghi de toan bo `root.innerHTML` moi lan doi man. Cai gi nam
   trong do se bien mat ngay man ke tiep. Nut noi phai song qua moi man nen
   gan thang vao body, dat z-index cao hon #vgb.

   VI SAO DAT BEN TRAI
   Goc phai duoi da co nut `.fab` dau cong cua nhieu man. Hai nut tron chong
   len nhau thi tren dien thoai bam nham la chuyen chac chan.

   XUNG HO
   Tro ly xung "He thong". Moi cau chu trong tep nay phai giu dung giong do,
   va tuyet doi khong duoc xung "em" - xem ca kiem thu_xung_ho.py. */

var TL_VAI = ['System Manager', 'Giám đốc', 'AP Giám đốc', 'Accounts Manager',
  'Manufacturing Manager', 'Purchase Manager', 'Sales Manager', 'Item Manager',
  'Quản lý cửa hàng'];

var tlMo = 0, tlBan = 0, tlNhatKy = '', tlLuot = 0;

function tlLaQuanLy() {
  for (var i = 0; i < TL_VAI.length; i++) if (hasRole(TL_VAI[i])) return 1;
  return 0;
}

/* v900 (anh Việt chọn 18/12): mọi nhân viên tạo được app Vagabond Atelier thì thấy nút trợ lý ở mọi màn,
   nói hoặc gõ việc muốn app làm. Cờ VGB_ATL_TAO do máy chủ trả trong ghim.lay. Hỏi cách dùng app vẫn chỉ quản lý. */
var VGB_ATL_TAO = false;
function tlDuocDung() {
  return tlLaQuanLy() || (VGB_ATL_TAO ? 1 : 0);
}

/* Lời mở đầu khung trợ lý theo việc người này làm được. */
function tlLoiGoi() {
  /* v941: tạo app mở cho mọi bộ phận, ví dụ không còn chỉ là việc Thu mua. */
  var app = VGB_ATL_TAO ? 'Muốn có app riêng thì nói hoặc gõ việc app làm, ví dụ: Tạo app mỗi thứ Hai viết 3 caption cho món bán chạy, ' +
    'hoặc: Tạo app mỗi sáng báo nguyên liệu sắp hết. Hệ thống mở bản xem trước để bạn xem lại rồi lưu.' : '';
  if (!tlLaQuanLy()) return app;
  return 'Hệ thống trả lời theo sổ tay của phần mềm: cách dùng từng màn hình và ý nghĩa các câu chặn. Sổ tay chưa có thì ' +
    'AI gợi ý nên mở màn nào, câu đó có nhãn vàng.<br><br>Hệ thống chưa đọc dữ liệu thật của tiệm, nên không trả lời được tồn kho hay tình trạng đơn. ' +
    'Việc cần quyết thì hỏi giám đốc.' + (app ? '<br><br>' + app : '');
}

/* Máy chủ báo người này tạo được app: bật cờ, gắn khung trợ lý và thêm nút trợ lý vào đầu màn đang mở. */
function tlBatChoApp(co) {
  if (!co || VGB_ATL_TAO) return;
  VGB_ATL_TAO = true;
  try { tlGan(); } catch (e) { }
  try {
    var vh = document.querySelector('.vh');
    if (!vh || vh.querySelector('#vgbTl') || typeof uiBSvg !== 'function') return;
    var nut = document.createElement('button');
    nut.className = 'ic'; nut.id = 'vgbTl'; nut.setAttribute('aria-label', 'Trợ lý');
    nut.innerHTML = uiBSvg('message-circle', 20);
    nut.onclick = function () { try { tlMo ? tlDong() : tlBat(); } catch (e) { } };
    var sau = vh.querySelector('#vgbAct') || vh.querySelector('#vgbAcc');
    vh.insertBefore(nut, sau || null);
  } catch (e) { }
}

function tlCss() {
  if (document.getElementById('tlCss')) return;
  var s = document.createElement('style');
  s.id = 'tlCss';
  s.textContent =
    /* Nut noi: KEO DI DUOC (anh Viet 27/08/2026).

       Ban cu dinh cung o goc duoi ben trai, va no che mat cac nut nam o goc
       do - man Lap phieu xuat huy la mot vi du, nut o duoi bi khuat han.
       Mot nut tro giup ma che mat nut lam viec that thi no dang can tro chu
       khong con tro giup.

       `touch-action:none` la BAT BUOC, khong phai cho dep: thieu no thi
       trinh duyet dien thoai hieu cu keo la cuon trang, va nut khong nhuc
       nhich mot mi li met nao. */
    '#tlNut{position:fixed;left:16px;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);' +
    'width:52px;height:52px;border-radius:26px;background:#05323C;color:#fff;border:0;' +
    'font-size:24px;line-height:1;box-shadow:0 6px 18px rgba(5,50,60,.42);cursor:grab;' +
    'display:flex;align-items:center;justify-content:center;z-index:12;' +
    'touch-action:none;user-select:none;-webkit-user-select:none}' +
    '#tlNut.keo{cursor:grabbing;opacity:.85;transform:scale(1.08)}' +
    /* v617: màn có thanh nút đáy (.vf) thì nút đứng TRÊN thanh đó, không đè nút. */
    'body.vgb-co-vf #tlNut{bottom:calc(env(safe-area-inset-bottom,0px) + var(--vgb-vf,0px) + 12px)}' +
    '#tlNen{position:fixed;inset:0;background:rgba(5,50,60,.42);z-index:13;display:none}' +
    '#tlKhung{position:fixed;left:0;right:0;bottom:0;max-height:82vh;background:#fff;' +
    'border-radius:18px 18px 0 0;z-index:14;display:none;flex-direction:column;' +
    'box-shadow:0 -8px 28px rgba(0,0,0,.22)}' +
    '#tlDau{flex:0 0 auto;padding:14px 16px 10px;border-bottom:1px solid #eef0f5;' +
    'display:flex;align-items:center;gap:10px}' +
    '#tlDau b{flex:1;font-size:16px;color:#05323C}' +
    '#tlDong{width:44px;height:44px;border:0;background:#f2f4f8;border-radius:10px;' +
    'font-size:19px;cursor:pointer;color:#5b6472}' +
    '#tlThan{flex:1;overflow-y:auto;padding:14px 16px;-webkit-overflow-scrolling:touch}' +
    '#tlChan{flex:0 0 auto;padding:10px 16px calc(env(safe-area-inset-bottom,0px) + 12px);' +
    'border-top:1px solid #eef0f5;display:flex;gap:8px}' +
    '#tlO{flex:1;padding:11px 12px;border:1.5px solid #e5e7eb;border-radius:10px;' +
    'font-size:15px;font-family:inherit;resize:none;height:44px;line-height:1.3}' +
    '#tlGui{flex:0 0 auto;padding:0 16px;border:0;border-radius:10px;background:#05323C;' +
    'color:#fff;font-size:15px;font-weight:600;cursor:pointer}' +
    '#tlGui:disabled{opacity:.5}' +
    '#tlMic{flex:0 0 auto;width:44px;height:44px;border:1.5px solid #e5e7eb;border-radius:10px;background:#fff;' +
    'color:#05323C;display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer}' +
    '#tlMic svg{width:22px;height:22px}#tlMic.on{background:#d92d20;border-color:#d92d20;color:#fff}' +
    '.tlTao{display:block;min-height:44px;padding:0 16px;margin:0 0 14px;border:0;border-radius:10px;' +
    'background:#05323C;color:#fff;font-size:14.5px;font-weight:600;cursor:pointer}' +
    '.tlH{background:#e8f7fb;color:#05323C;border-radius:12px;padding:10px 12px;' +
    'margin:0 0 10px auto;max-width:88%;font-size:14.5px;line-height:1.5;width:fit-content}' +
    '.tlT{background:#f7f8fa;border-radius:12px;padding:11px 13px;margin:0 0 6px;' +
    'font-size:14.5px;line-height:1.6;white-space:pre-wrap;color:#16181d}' +
    '.tlN{font-size:13px;color:#667085;margin:0 0 14px;display:flex;gap:12px;' +
    'align-items:center;flex-wrap:wrap}' +
    '.tlBao{border:0;background:transparent;color:#b45309;font-size:13px;min-height:44px;' +
    'cursor:pointer;padding:2px 0;text-decoration:underline}' +
    /* v951: nhãn câu AI gợi ý, đứng ngay trên câu trả lời trong cùng khung vàng. */
    '.tlT.tlGy{background:#fffaeb;border:1px solid #fedf89}' +
    '.tlGyN{font-size:13px;font-weight:700;color:#93370d;line-height:1.45;margin-bottom:6px}' +
    'details:not([open]) .tltTra{display:none}.tltTra a{display:inline-flex;align-items:center;min-height:44px}' +
    '.tlBao[disabled]{color:#667085;text-decoration:none;cursor:default}' +
    '.tlGoi{font-size:13px;color:#6b7280;line-height:1.6;margin-bottom:12px}' +
    '.tlT.tlMd{white-space:normal}' +
    '#tlSoTay{flex:0 0 auto;height:44px;padding:0 12px;border:0;border-radius:10px;' +
    'background:#e8f7fb;color:#05323C;font-size:13.5px;font-weight:700;cursor:pointer}';
  document.head.appendChild(s);
}

function tlThemHoi(t) {
  var d = document.createElement('div');
  d.className = 'tlH';
  d.textContent = t;
  document.getElementById('tlThan').appendChild(d);
}

/* Moi cau tra loi keo theo dung mot nut bao. Nut do cam co vao DUNG dong
   nhat ky cua cau tra loi day, khong phai vao cau gan nhat. */
function tlThemTra(t, maNhatKy, nguon, loai) {
  var than = document.getElementById('tlThan');
  var d = document.createElement('div');
  d.className = 'tlT tlMd';
  /* v554: ve cau tra loi bang CUNG bo ve voi man So tay (50-so-tay.js), de
     nut [[...]] hien nhu nut that, bang hien thanh bang. stMd thoat ky tu
     TRUOC roi moi chen the, nen chu cua mo hinh khong chen duoc HTML. */
  try { stCss(); d.innerHTML = stMd(t); } catch (e) { d.textContent = t; }
  if (loai === 'goi_y') {
    d.className = 'tlT tlMd tlGy';
    var nhan = document.createElement('div');
    nhan.className = 'tlGyN';
    nhan.textContent = 'AI gợi ý, sổ tay chưa có mục này. Hỏi lại quản lý trước khi làm.';
    d.insertBefore(nhan, d.firstChild);
  }
  than.appendChild(d);
  var c = document.createElement('div');
  c.className = 'tlN';
  var nut = document.createElement('button');
  nut.className = 'tlBao';
  nut.textContent = 'Báo cáo lỗi / Không hữu ích';
  if (!maNhatKy) nut.disabled = true;
  nut.onclick = async function () {
    nut.disabled = true;
    nut.textContent = 'Đang gửi...';
    try {
      await api('vagabond.tro_ly.bao_loi', { nhat_ky: maNhatKy });
      nut.textContent = 'Đã ghi nhận, quản lý sẽ xem lại';
    } catch (e) {
      nut.disabled = false;
      nut.textContent = 'Báo cáo lỗi / Không hữu ích';
      toast(errMsg(e), 4000);
    }
  };
  c.appendChild(nut);
  if (nguon && nguon.length) {
    var n = document.createElement('span');
    n.textContent = 'Tra theo: ' + nguon.slice(0, 3).join(', ');
    c.appendChild(n);
  }
  than.appendChild(c);
  than.scrollTop = than.scrollHeight;
}

async function tlGui() {
  if (tlBan) return;
  var o = document.getElementById('tlO');
  var cau = (o.value || '').trim();
  if (!cau) return;
  tlBan = 1;
  /* Lượt gửi gắn với lần mở trợ lý và màn đang đứng: đóng trợ lý hay chuyển màn thì bỏ câu trả lời về muộn. */
  var luot = ++tlLuot, conMan = vgbManNay();
  var cu = function () { return luot !== tlLuot || !tlMo || !conMan(); };
  o.value = '';
  document.getElementById('tlGui').disabled = true;
  tlThemHoi(cau);
  var cho = document.createElement('div');
  cho.className = 'tlT';
  cho.textContent = 'Đang tra sổ tay...';
  document.getElementById('tlThan').appendChild(cho);
  document.getElementById('tlThan').scrollTop = 9e9;
  try {
    /* v900: câu xin tạo app thì mở màn tạo app với câu đó, không hỏi sổ tay. */
    var hc = null;
    if (VGB_ATL_TAO || !tlLaQuanLy()) {
      try { hc = await api('vagabond.atelier.hieu_cau', { cau: cau }); } catch (e1) { hc = null; }
      if (cu()) { cho.remove(); if (luot === tlLuot) { tlBan = 0; document.getElementById('tlGui').disabled = false; } return; }
    }
    if (hc && hc.tao_app && hc.duoc) {
      cho.remove();
      tlBan = 0;
      document.getElementById('tlGui').disabled = false;
      tlDong();
      /* v941: câu là App AI thì mở thẳng màn App AI, không qua màn Tạo app của Thu mua. */
      if (hc.loai === 'app_ai' && typeof atlAiMoi === 'function') return atlAiMoi(hc.cau || cau);
      return tlMoTaoApp(hc.cau || cau);
    }
    if (hc && hc.ly_do) {
      cho.remove();
      tlThemTra(hc.ly_do, '', []);
      if (hc.chua_co && hc.duoc) tlThemNutTao(cau);
    } else if (!tlLaQuanLy()) {
      cho.remove();
      tlThemTra('Trợ lý hướng dẫn cách dùng app hiện chỉ mở cho quản lý. Bạn vẫn tạo được app riêng: nói hoặc gõ việc app làm, ' +
        'ví dụ: Tạo app mỗi sáng báo nguyên liệu sắp hết. Cần hướng dẫn thì mở Sổ tay.', '', []);
    } else {
      var r = await api('vagabond.tro_ly.hoi', { cau_hoi: cau, man: VGB_TD || '' });
      cho.remove();
      if (luot !== tlLuot) return;
      tlThemTra((r && r.tra_loi) || '', (r && r.nhat_ky) || '', (r && r.nguon) || [], (r && r.loai) || '');
    }
  } catch (e) {
    cho.remove();
    if (luot !== tlLuot) return;
    tlThemTra(errMsg(e), '', []);
  }
  tlBan = 0;
  document.getElementById('tlGui').disabled = false;
}

/* Mở màn tạo app với câu vừa nói, chạy xem trước luôn (Vagabond Atelier, 70-gom-mua.js). */
function tlMoTaoApp(cau) {
  atlMoi();
  ATL.cau = [cau];
  go(scrAtelierTao);
  return atlGoi({ cau: cau }, null);
}

/* Câu xin loại app chưa có: vẫn cho một nút mở màn tạo app để chọn so giá hay theo dõi giá. */
function tlThemNutTao(cau) {
  var b = document.createElement('button');
  b.type = 'button';
  b.className = 'tlTao';
  b.textContent = 'Tạo app so giá hoặc theo dõi giá';
  b.onclick = function () { tlDong(); atlMoi(); ATL.cau = []; go(scrAtelierTao); };
  var t = document.getElementById('tlThan');
  t.appendChild(b);
  t.scrollTop = 9e9;
}

function tlDong() {
  try { if (typeof atlDungNghe === 'function') atlDungNghe(); } catch (e) { }
  tlMo = 0;
  /* Câu đang chờ trả lời thuộc lần mở này: đóng là bỏ, mở lại thì gửi được ngay. */
  tlLuot++;
  tlBan = 0;
  var g = document.getElementById('tlGui'); if (g) g.disabled = false;
  document.getElementById('tlNen').style.display = 'none';
  document.getElementById('tlKhung').style.display = 'none';
}

/* Lời mở đầu và chữ gợi ý trong ô đọc lại mỗi lần mở: cờ tạo app có thể về sau khi khung đã gắn. */
function tlVeGoi() {
  var g = document.getElementById('tlGoi');
  if (g && g.parentNode && g.parentNode.children.length === 1) g.innerHTML = tlLoiGoi();
  var ten = document.getElementById('tlTen');
  if (ten) ten.textContent = tlLaQuanLy() ? 'Trợ lý hướng dẫn' : 'Trợ lý tạo app';
  var o = document.getElementById('tlO');
  if (o) o.placeholder = tlLaQuanLy() ? (VGB_ATL_TAO ? 'Hỏi cách dùng app, hoặc nói việc muốn app làm' : 'Nhập câu hỏi về cách dùng app') :
    'Nói hoặc gõ việc muốn app làm';
}

function tlBat() {
  try { tlVeGoi(); } catch (e) { }
  tlMo = 1;
  document.getElementById('tlNen').style.display = 'block';
  document.getElementById('tlKhung').style.display = 'flex';
  var o = document.getElementById('tlO');
  if (o) o.focus();
}

/* ---------- Keo nut tro ly di cho khac ----------

   BA DIEU PHAI DUNG, thieu mot la nut thanh vo dung:

   1. KEO XONG KHONG DUOC MO HOP THOAI. Cham va keo tren dien thoai deu la
      mot chuoi pointerdown roi pointerup, nen neu khong phan biet thi moi
      lan keo xong hop thoai tro ly bat len. Phan biet bang QUANG DUONG da
      di: duoi 6 diem thi coi la cham, tu 6 diem tro len la keo.
   2. KHONG DUOC RA NGOAI MAN HINH. Keo qua tay mot cai la nut bien mat va
      khong co cach nao lay lai. Kep lai trong mep man hinh, chua 4 diem.
   3. PHAI NHO CHO. Nguoi dung keo mot lan roi doi man, hay dong app mo lai,
      ma nut nhay ve cho cu thi ho phai keo lai mai. Nho trong bo nho trinh
      duyet cua may do - moi may mot cho, khong dinh sang may khac.

   Nho theo hai o `left` va `top` thay vi `bottom`: doi man hinh xoay ngang
   hay ban phim bung len thi `bottom` nhay lung tung. */
var TL_CHO = 'vgbTroLyCho';

function tlDocCho() {
  try {
    var t = JSON.parse(localStorage.getItem(TL_CHO) || 'null');
    if (t && typeof t.x === 'number' && typeof t.y === 'number') return t;
  } catch (e) { }
  return null;
}

function tlKep(nut, x, y) {
  var m = 4;
  var w = nut.offsetWidth || 52, h = nut.offsetHeight || 52;
  var mx = Math.max(m, Math.min(x, window.innerWidth - w - m));
  var my = Math.max(m, Math.min(y, window.innerHeight - h - m));
  return { x: mx, y: my };
}

function tlDatCho(nut, x, y) {
  var v = tlKep(nut, x, y);
  nut.style.left = v.x + 'px';
  nut.style.top = v.y + 'px';
  nut.style.bottom = 'auto';
  nut.style.right = 'auto';
  return v;
}

function tlChoKeo(nut) {
  /* Cho da nho tu lan truoc. Doi ngay luc gan, truoc khi ai kip nhin thay
     no o cho cu. */
  var cu = tlDocCho();
  if (cu) tlDatCho(nut, cu.x, cu.y);

  var dangKeo = 0, daDi = 0, lechX = 0, lechY = 0, maCham = null;

  nut.addEventListener('pointerdown', function (e) {
    dangKeo = 1; daDi = 0; maCham = e.pointerId;
    var o = nut.getBoundingClientRect();
    lechX = e.clientX - o.left;
    lechY = e.clientY - o.top;
    try { nut.setPointerCapture(e.pointerId); } catch (e2) { }
  });

  nut.addEventListener('pointermove', function (e) {
    if (!dangKeo || e.pointerId !== maCham) return;
    var x = e.clientX - lechX, y = e.clientY - lechY;
    var o = nut.getBoundingClientRect();
    daDi += Math.abs(x - o.left) + Math.abs(y - o.top);
    if (daDi >= 6) nut.classList.add('keo');
    tlDatCho(nut, x, y);
  });

  function xong(e) {
    if (!dangKeo || (e && e.pointerId !== maCham)) return;
    dangKeo = 0;
    nut.classList.remove('keo');
    try { nut.releasePointerCapture(maCham); } catch (e2) { }
    if (daDi < 6) return;   /* cham nhe, de onclick lo viec mo hop thoai */
    var o = nut.getBoundingClientRect();
    var v = tlKep(nut, o.left, o.top);
    tlDatCho(nut, v.x, v.y);
    try { localStorage.setItem(TL_CHO, JSON.stringify(v)); } catch (e3) { }
  }
  nut.addEventListener('pointerup', xong);
  nut.addEventListener('pointercancel', xong);

  /* Vua keo xong thi CHAN cu bam do lai, khong thi hop thoai bat len ngay
     sau moi lan keo. Dung capture de chan truoc khi onclick chay. */
  nut.addEventListener('click', function (e) {
    if (daDi >= 6) { e.stopPropagation(); e.preventDefault(); daDi = 0; }
  }, true);

  /* Xoay man hinh hay ban phim bung len lam man hep lai: keo nut ve trong
     mep, khong de no nam ngoai roi mat hut. */
  window.addEventListener('resize', function () {
    var o = nut.getBoundingClientRect();
    if (!o.width) return;
    tlDatCho(nut, o.left, o.top);
  });
}

function tlGan() {
  if (document.getElementById('tlNut') || !tlDuocDung()) return;
  tlCss();

  var nut = document.createElement('button');
  nut.id = 'tlNut';
  nut.setAttribute('aria-label', 'Trợ lý hướng dẫn');
  nut.innerHTML = '&#128172;';
  nut.onclick = function () { tlMo ? tlDong() : tlBat(); };
  document.body.appendChild(nut);
  tlChoKeo(nut);

  var nen = document.createElement('div');
  nen.id = 'tlNen';
  nen.onclick = tlDong;
  document.body.appendChild(nen);

  var k = document.createElement('div');
  k.id = 'tlKhung';
  k.innerHTML =
    '<div id="tlDau"><b id="tlTen">Trợ lý hướng dẫn</b>' +
    '<button id="tlSoTay">Sổ tay</button>' +
    '<button id="tlDong" aria-label="Đóng">&#10005;</button></div>' +
    '<div id="tlThan"><div class="tlGoi" id="tlGoi"></div></div>' +
    '<div id="tlChan">' +
    '<textarea id="tlO" maxlength="400"></textarea>' +
    '<button type="button" id="tlMic" data-atlmic="tlO" aria-label="Nói thay vì gõ"></button>' +
    '<button id="tlGui">Gửi</button></div>';
  document.body.appendChild(k);

  document.getElementById('tlDong').onclick = tlDong;
  /* Nut So tay trong khung tro ly (v554): dong khung roi mo man So tay. Di
     qua vgbGo vi do la cua duy nhat dat dia chi /so-tay. */
  document.getElementById('tlSoTay').onclick = function () { tlDong(); vgbGo('SOTAY'); };
  document.getElementById('tlGui').onclick = tlGui;
  /* v900: nút micro dùng chung bộ nghe của Vagabond Atelier (atlNghe, 70-gom-mua.js). */
  var mic = document.getElementById('tlMic');
  if (typeof ATL_MIC === 'string') mic.innerHTML = ATL_MIC;
  mic.onclick = function () { if (typeof atlNghe === 'function') atlNghe(mic); };
  tlVeGoi();
  document.getElementById('tlO').addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); tlGui(); }
  });
}

/* ===== Man Cai dat > Tro ly ==========================================
   Anh Viet 26/08/2026: "Anh khong thay cho anthropic key de nhap vao?"
   Dung, ban truoc chi them o do vao Cai dat ben Desk chu khong co duong
   nao trong app. Man nay la duong do.

   O khoa KHONG BAO GIO hien lai gia tri da luu, ke ca voi giam doc. De
   trong la giu nguyen khoa cu; muon go han thi go chu xoa. */

var tlcD = null;

async function scrTroLyCaiDat() {
  if (qvChan('CDTL', 'Trợ lý')) return;
  frame('Trợ lý', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc cấu hình...</div></div>');
  try { tlcD = await api('vagabond.tro_ly.cai_dat', {}); }
  catch (e) {
    frame('Trợ lý', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  if (tlcD.chi_doc) return nsDsChiDoc('Trợ lý', tlcD.dong, tlcD.an);
  tlcVe();
}

function tlcVe() {
  var d = tlcD;
  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:13px;color:#667085">TRỢ LÝ HƯỚNG DẪN DÙNG APP</div>' +
    '<div style="font-size:14px;color:#374151;line-height:1.6;margin-top:4px">' +
    'Nút bong bóng ở góc trên bên phải màn hình. Trợ lý chỉ giải thích <b>cách dùng app</b> ' +
    'dựa trên tài liệu của chính phần mềm, <b>chưa đọc dữ liệu thật</b> của tiệm và ' +
    'không thay ai quyết việc. Sổ tay không có thì AI gợi ý nên mở màn nào, có nhãn vàng. Việc tiền, kho, ' +
    'phân quyền, chính sách thì không gợi ý, chỉ nói nên hỏi ai.</div></div>';

  html += '<div class="card" role="button" tabindex="0" data-phim="1" data-tlcthieu="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;' +
    'min-height:56px;padding:8px 14px;cursor:pointer"><span style="flex:1;min-width:0"><b style="font-size:15px">Câu sổ tay còn thiếu</b>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:2px;line-height:1.5">Câu nhân viên hỏi mà sổ tay chưa có, để viết bổ sung.</div></span>' +
    '<span aria-hidden="true" style="color:#667085;font-size:22px">›</span></div>';

  html += '<div class="card" style="padding:11px 12px">' + kmHangChip(
    posChipNut('data-tlcbat="1"', d.bat ? '● Đang bật' : '○ Đang tắt', !!d.bat)) +
    '<div style="font-size:13px;color:#667085;margin-top:7px">Tắt thì nút trợ lý vẫn hiện nhưng không trả lời.</div></div>';

  /* v967: bot Zalo dùng chung sổ tay, khoá và hạn mức với trợ lý này. Người bật là người nhận câu cần quyết. */
  html += '<div class="sec">Bot Zalo</div><div class="card" id="tlcZalo" style="padding:11px 12px">' + kmHangChip(
    posChipNut('data-tlczalo="1"', d.zalo_bat ? '● Đang bật' : '○ Đang tắt', !!d.zalo_bat)) +
    '<div style="font-size:13px;color:#374151;margin-top:7px;line-height:1.6">Nhân viên đã nối Zalo nhắn bot, gửi được ảnh màn hình. ' +
    'Bot trả lời theo sổ tay. Xin duyệt, lương, giá, chính sách hay sổ tay chưa có thì bot nhắn riêng giám đốc.</div>' +
    '<div style="font-size:13px;color:#667085;margin-top:6px;line-height:1.6">' + num(d.zalo_da_noi || 0) + ' người đã nối Zalo. ' +
    (d.zalo_nguoi ? 'Câu cần quyết gửi cho ' + h(d.zalo_nguoi) + '.' : 'Giám đốc nào bật thì câu cần quyết gửi vào Zalo người đó.') + '</div>' +
    (d.zalo_bat && !d.doiZalo && !d.zalo_nguoi_noi
      ? '<div style="font-size:13px;color:#b45309;margin-top:6px;line-height:1.6">⚠️ ' + h(d.zalo_nguoi || 'Chưa có giám đốc nào') + (d.zalo_nguoi ? ' chưa nối Zalo nên không nhận được câu cần quyết.' : ' nhận câu cần quyết. Tắt, lưu, rồi giám đốc bật lại.') + '</div>' : '') +
    '</div>';

  html += '<div class="sec">Khoá API</div><div class="card" style="padding:12px 14px">' +
    (d.co_khoa
      ? '<div style="font-size:13px;color:#15803d;font-weight:600">✅ Đã khai khoá</div>' +
        '<div style="font-size:12px;color:#6b7280;line-height:1.6;margin-top:3px">' +
        'Khoá đã lưu thì không xem lại được từ đây, kể cả giám đốc. Muốn thay thì gõ khoá mới vào ô dưới. ' +
        'Gõ chữ <b>xoá</b> rồi lưu là gỡ hẳn khoá.</div>'
      : '<div style="font-size:13px;color:#b3261e;font-weight:600">⚠️ Chưa có khoá, trợ lý chưa trả lời được</div>' +
        '<div style="font-size:12px;color:#6b7280;line-height:1.6;margin-top:3px">' +
        'Lấy khoá trong trang quản trị tài khoản Anthropic rồi dán vào ô dưới.</div>') +
    '<input class="tin" id="tlcKhoa" type="password" autocomplete="new-password" ' +
    'value="' + h(d.nhapKhoa || '') + '" placeholder="' + (d.co_khoa ? 'Để trống là giữ nguyên khoá cũ' : 'Dán khoá API vào đây') + '" ' +
    'style="width:100%;margin-top:9px"></div>';

  html += '<div class="sec">Hạn mức dùng</div><div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;gap:10px;align-items:center">' +
    '<span style="font-size:13px;color:#374151;flex:1">Mỗi người một ngày</span>' +
    '<input class="tin" id="tlcNgay" type="text" data-oso="1" min="1" value="' + h(String(d.luot_ngay)) + '" style="width:110px"></div>' +
    '<div style="display:flex;gap:10px;align-items:center;margin-top:9px">' +
    '<span style="font-size:13px;color:#374151;flex:1">Cả tiệm một tháng</span>' +
    '<input class="tin" id="tlcThang" type="text" data-oso="1" min="1" value="' + h(String(d.luot_thang)) + '" style="width:110px"></div>' +
    '<div style="font-size:13px;color:#667085;margin-top:9px;line-height:1.6">' +
    'Hết hạn mức thì máy chặn trước khi gọi, nên không phát sinh thêm chi phí. ' +
    'Tháng này đã hỏi ' + num(d.da_hoi_thang_nay) + ' lượt, hôm nay ' + num(d.da_hoi_hom_nay) + ' lượt.' +
    (d.bao_loi_thang_nay ? ' Có ' + num(d.bao_loi_thang_nay) + ' câu bị báo là chưa hữu ích.' : '') +
    '</div></div>';

  /* v746 (anh Việt 08/12/2026): chọn mô hình từ danh sách Anthropic, không gõ tay; một ô chung cho mọi việc dùng AI.
     Luật 2b.17 (Codex #684): thẻ bấm đứng trước; cảnh báo chỉ một dòng ngắn trong thẻ, giải thích thu vào "Xem thêm". */
  var mh = d.mo_hinh || '', cb = (d.mo_hinh_canh_bao && !tlcD.doiMh) ? d.mo_hinh_canh_bao : null;
  html += '<div class="sec">Mô hình AI</div>' +
    '<div class="card" id="tlcMhThe" style="padding:6px 14px 4px">' +
    '<div role="button" tabindex="0" data-phim="1" data-tlcmh="1" style="display:flex;align-items:center;gap:10px;min-height:56px;cursor:pointer">' +
    '<span style="flex:1;min-width:0"><b style="font-size:15px;color:#111827">' + h(mh ? (d.mo_hinh_ten || mh) : 'Theo hệ thống') + '</b>' +
    (cb
      ? '<div id="tlcMhCanh" style="font-size:13px;color:#b45309;margin-top:2px;line-height:1.5">⚠️ Bản này đã ngừng, đang tạm dùng ' + h(cb.moi) + '.</div>'
      : '<div style="font-size:13px;color:#6b7280;margin-top:2px;line-height:1.5">' +
        h((mh ? 'Chọn riêng.' : 'Đang dùng ' + (d.mo_hinh_mac_dinh_ten || d.mo_hinh_mac_dinh) + '.') + (tlcD.doiMh ? ' Chưa lưu.' : '')) + '</div>') +
    '</span><span aria-hidden="true" style="color:#667085;font-size:22px">›</span></div>' +
    '<details style="border-top:1px solid #f0f2f5;font-size:13px;color:#6b7280;line-height:1.6">' +
    '<summary style="min-height:44px;display:flex;align-items:center;cursor:pointer">Xem thêm</summary>' +
    '<div style="padding:0 0 10px">' +
    (cb ? h(cb.cu) + ' đã bị Anthropic ngừng nên hệ thống tự chuyển sang ' + h(cb.moi) + '. Chạm thẻ trên, chọn lại mô hình rồi bấm Lưu cấu hình để tắt cảnh báo.<br>' : '') +
    'Áp chung cho trợ lý hướng dẫn, đọc hồ sơ ứng viên, AI soạn chữ bài đăng và trợ lý trả lời khách. ' +
    'Mô hình đang dùng bị ngừng thì hệ thống tự chuyển sang bản mới nhất cùng dòng và báo ở thẻ này.</div></details></div>';

  html += '<div class="sec">Ai được hỏi</div>' +
    '<div class="card" style="padding:12px 14px;font-size:13px;color:#374151;line-height:1.7">' +
    (d.vai_duoc_hoi || []).map(function (v) { return '· ' + h(v); }).join('<br>') +
    '<div style="font-size:13px;color:#667085;margin-top:7px">Đang mở cho cấp quản lý dùng thử. Mở rộng thì báo bộ phận kỹ thuật.</div></div>';

  var b = frame('Trợ lý', html, {
    footer: '<button class="btn" id="tlcLuu" style="margin:0;width:100%">Lưu cấu hình</button>'
  });

  b.onclick = function (e) {
    var t = e.target.closest('[data-tlcbat]');
    if (t) { tlcGiuO(); tlcD.bat = tlcD.bat ? 0 : 1; return tlcVe(); }
    if (e.target.closest('[data-tlczalo]')) { tlcGiuO(); tlcD.zalo_bat = tlcD.zalo_bat ? 0 : 1; tlcD.doiZalo = 1; return tlcVe(); }
    if (e.target.closest('[data-tlcmh]')) return tlcChonMh();
    if (e.target.closest('[data-tlcthieu]')) return go(scrTroLyThieu);
  };
  document.getElementById('tlcLuu').onclick = tlcLuu;
}

/* v746 (Codex #684, loại 8): vẽ lại màn thì đọc các ô đang gõ dở vào tlcD trước, kẻo khoá mới và hạn mức
   vừa sửa bị trả về giá trị cũ rồi bấm Lưu thì mất. Lưu xong tlcD lấy lại từ máy chủ nên nhapKhoa tự hết. */
function tlcGiuO() {
  var k = document.getElementById('tlcKhoa'), n = document.getElementById('tlcNgay'), t = document.getElementById('tlcThang');
  if (k) tlcD.nhapKhoa = k.value;
  if (n && n.value !== '') tlcD.luot_ngay = n.value;
  if (t && t.value !== '') tlcD.luot_thang = t.value;
}

/* v746: mở danh sách mô hình đọc thẳng từ Anthropic (chỉ có bản còn phục vụ). */
async function tlcChonMh() {
  var kq = null;
  busy(true);
  try { kq = await api('vagabond.tro_ly.danh_sach_mo_hinh', {}); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không đọc được danh sách mô hình. Thử lại sau ít phút.'); }
  busy(false);
  var ds = (kq && kq.ds) || [];
  if (!ds.length) return baoTin((kq && kq.loi) || 'Anthropic chưa trả về mô hình nào cho khoá này. Kiểm tra khoá API rồi thử lại.');
  var items = [{ value: '', label: 'Theo hệ thống (' + (tlcD.mo_hinh_mac_dinh_ten || tlcD.mo_hinh_mac_dinh) + ')',
    phu: 'Khuyên dùng. Hệ thống tự đổi sang bản mới khi bản đang dùng bị ngừng.' }];
  ds.forEach(function (x) {
    items.push({ value: x.id, label: x.ten + (x.mac_dinh ? ' (mặc định)' : ''), phu: x.mo_ta, tim: x.id });
  });
  sheet('Chọn mô hình AI', items, tlcD.mo_hinh || '', function (it) {
    if ((it.value || '') === (tlcD.mo_hinh || '')) return;
    tlcD.mo_hinh = it.value || '';
    tlcD.mo_hinh_ten = it.value ? it.label.replace(/ \(mặc định\)$/, '') : '';
    tlcD.doiMh = 1;
    tlcGiuO();
    tlcVe();
  }, items.length > 8);
}

async function tlcLuu() {
  var khoa = (document.getElementById('tlcKhoa') || {}).value || '';
  busy(true);
  try {
    tlcD = await api('vagabond.tro_ly.luu_cai_dat', {
      bat: tlcD.bat ? 1 : 0,
      khoa: khoa,
      /* Trống là giữ nguyên; 'theo_he_thong' là bỏ mô hình riêng (tro_ly.MO_HINH_THEO_HE_THONG). */
      mo_hinh: tlcD.doiMh ? (tlcD.mo_hinh || 'theo_he_thong') : '',
      luot_ngay: (document.getElementById('tlcNgay') || {}).value || 0,
      luot_thang: (document.getElementById('tlcThang') || {}).value || 0,
      zalo_bat: tlcD.doiZalo ? (tlcD.zalo_bat ? 1 : 0) : null
    });
    busy(false);
    toast(tlcD.co_khoa ? 'Đã lưu. Trợ lý sẵn sàng trả lời.' : 'Đã lưu. Vẫn chưa có khoá API.', 3500);
    tlcVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không lưu được'); }
}

/* ===== v951 Câu sổ tay còn thiếu ======================================
   Câu trợ lý không tìm ra mục sổ tay, câu AI phải gợi ý, câu bị người hỏi báo sai. Người viết sổ tay
   đọc danh sách này để biết viết gì tiếp, viết xong thì đánh dấu. Có người hỏi lại sau khi đánh dấu
   thì câu tự quay về nhóm Cần viết (máy chủ gom, tro_ly_ai_thuan.gom_cau). */
var TLT = null, TLT_TT = 'can', TLT_LOAI = '', TLT_NGAY = 30, TLT_TIM = '', TLT_LOI = '';
var TLT_TT_DS = [['can', 'Cần viết'], ['da', 'Đã viết'], ['', 'Tất cả']];
var TLT_LOAI_DS = [['', 'Mọi loại'], ['Sổ tay thiếu', 'Thiếu'], ['AI gợi ý', 'Gợi ý'], ['Bị báo sai', 'Báo sai']];
var TLT_NGAY_DS = [[7, '7 ngày'], [30, '30 ngày'], [90, '90 ngày']];

function tltLoc(ds, tt, loai, tim) {
  var tu = stBoDau(tim).split(/\s+/).filter(Boolean);
  return ds.filter(function (x) {
    if (tt && (tt === 'da') !== !!x.da) return false;
    if (!locKhop(loai, x.loai)) return false;
    var c = stBoDau(x.cau);
    return tu.every(function (t) { return c.indexOf(t) >= 0; });
  });
}

function tltChip(attr, chu, chon) {
  return posChipNut(attr, chu, chon, false, '#0B7C93').replace('line-height:1.2"', 'line-height:1.2;min-height:44px"');
}

function tltThe(x) {
  var m = x.da ? ['#dcfae6', '#067647', 'Đã viết'] : ['#fef0c7', '#93370d', 'Cần viết'];
  return '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
    '<div style="display:flex;gap:8px;align-items:flex-start"><b style="flex:1;min-width:0;font-size:15px;line-height:1.45;overflow-wrap:anywhere">' + h(x.cau) + '</b>' +
    '<span style="flex:none;background:' + m[0] + ';color:' + m[1] + ';font-weight:700;font-size:13px;border-radius:999px;padding:4px 10px">' + m[2] + '</span></div>' +
    '<div style="font-size:13px;color:#4a5061;margin-top:4px">' + h(x.loai) + ' · hỏi ' + num(x.lan) + ' lần · gần nhất ' +
    h(x.luc.slice(8, 10) + '/' + x.luc.slice(5, 7) + ' ' + x.luc.slice(11, 16)) + '</div>' +
    '<details style="font-size:13.5px;color:#4a5061"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;text-decoration:underline">Xem câu đã trả lời</summary>' +
    '<div class="tltTra">' + stMd(x.tra_loi) + '</div></details>' +
    '<button class="btn gh" data-tltda="' + h(x.ten[0]) + '" style="min-height:44px">' + (x.da ? 'Chuyển lại Cần viết' : 'Đánh dấu đã viết') + '</button></div>';
}

function tltDanhSach() {
  var ds = TLT.ds, loc = tltLoc(ds, TLT_TT, TLT_LOAI, TLT_TIM);
  if (!ds.length) return '<div class="emp"><div class="e1">📖</div><div>Khoảng ngày này chưa có câu nào sổ tay thiếu. Quản lý hỏi trợ lý mà sổ tay chưa có thì câu đó hiện ở đây.</div></div>';
  if (!loc.length) return '<div class="emp"><div class="e1">🔎</div><div>Không có câu khớp bộ lọc. Chọn Tất cả, Mọi loại hoặc xoá chữ trong ô tìm.</div></div>';
  return loc.map(tltThe).join('');
}

async function scrTroLyThieu() {
  if (qvChan('CDTL', 'Câu sổ tay còn thiếu')) return;
  frame('Câu sổ tay còn thiếu', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc nhật ký trợ lý...</div></div>');
  var conMan = vgbManNay(scrTroLyThieu);
  var kq = null, loi = '';
  try { kq = await api('vagabond.tro_ly.cau_thieu', { so_ngay: TLT_NGAY }); }
  catch (e) { loi = (e && e.message) || 'mất kết nối'; }
  if (!conMan()) return;
  TLT = kq; TLT_LOI = loi;
  tltVe();
}

function tltVe() {
  if (!TLT) {
    frame('Câu sổ tay còn thiếu', '<div class="card" style="padding:14px;font-size:14px;line-height:1.55;color:#9b1c1c">Chưa tải được danh sách: ' + h(TLT_LOI) +
      '. Kiểm mạng rồi bấm Tải lại.</div>', { footer: '<button class="btn gh" id="tltTai">Tải lại</button>' });
    document.getElementById('tltTai').onclick = scrTroLyThieu;
    return;
  }
  stCss(); tlCss();
  var dem = function (tt) { return tltLoc(TLT.ds, tt, TLT_LOAI, TLT_TIM).length; };
  var html = locGonThe([{ ten: 'Trạng thái', html: kmHangChip(TLT_TT_DS.map(function (n) { return tltChip('data-tlttt="' + n[0] + '"', h(n[1]) + ' <span data-dem="1">' + dem(n[0]) + '</span>', TLT_TT === n[0]); }).join('')) },
    { ten: 'Loại', tap: TLT_LOAI, html: kmHangChip(TLT_LOAI_DS.map(function (n) { return tltChip('data-tltloai="' + h(n[0]) + '"', h(n[1]), TLT_LOAI === n[0]); }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(TLT_NGAY_DS.map(function (n) { return tltChip('data-tltngay="' + n[0] + '"', h(n[1]), TLT_NGAY === n[0]); }).join('')) }]) +
    '<div class="card" style="padding:10px 12px;margin-top:10px"><input class="tin" id="tltTim" style="min-height:44px;font-size:15px;font-weight:500;text-align:left;padding:0 16px" placeholder="Tìm trong câu hỏi" value="' + h(TLT_TIM) + '"></div>' +
    '<div id="tltDs">' + tltDanhSach() + '</div>';
  var b = frame('Câu sổ tay còn thiếu', html);
  b.onclick = tltBam;
  b.oninput = function (e) {
    if (!e.target || e.target.id !== 'tltTim') return;
    TLT_TIM = e.target.value;
    document.getElementById('tltDs').innerHTML = tltDanhSach();
    TLT_TT_DS.forEach(function (n) { var o = b.querySelector('[data-tlttt="' + n[0] + '"] [data-dem]'); if (o) o.textContent = dem(n[0]); });
    locGonLamMoi(b.querySelector('[data-lcg]'));
  };
}

async function tltBam(e) {
  var x;
  if ((x = e.target.closest('[data-tlttt]'))) { TLT_TT = x.getAttribute('data-tlttt'); return tltVe(); }
  if ((x = e.target.closest('[data-tltloai]'))) { TLT_LOAI = x.getAttribute('data-tltloai'); return tltVe(); }
  if ((x = e.target.closest('[data-tltngay]'))) { TLT_NGAY = +x.getAttribute('data-tltngay'); return scrTroLyThieu(); }
  if (!(x = e.target.closest('[data-tltda]'))) return;
  var ma = x.getAttribute('data-tltda'), c = TLT.ds.filter(function (d) { return d.ten[0] === ma; })[0];
  if (!c || x.disabled) return;
  x.disabled = true;
  var conMan = vgbManNay();
  try {
    await api('vagabond.tro_ly.danh_dau_bo_sung', { ten: JSON.stringify(c.ten), da: c.da ? 0 : 1 });
    c.da = c.da ? 0 : 1;
    toast(c.da ? 'Đã đánh dấu là đã viết.' : 'Đã chuyển lại Cần viết.');
    if (conMan()) tltVe();
  } catch (er) {
    x.disabled = false;
    toast((er && er.message) || 'Chưa lưu được. Bấm lại lần nữa.');
  }
}
