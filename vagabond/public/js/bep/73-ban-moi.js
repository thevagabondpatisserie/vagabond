/* ---------- v657: biết máy chủ đã có bản app mới, tải lại cho kịp ----------

   Dễ báo 14/11/2026: phiếu tạm tính HDB-26-11-02668 in 13:11 có mã QR chỉ
   còn một góc, đúng lỗi v655 đã sửa và deploy 01:43 cùng ngày. Máy quầy để
   trang app mở từ hôm trước nên vẫn chạy bản cũ. App nạp mã một lần lúc mở
   trang, không biết máy chủ đã có bản mới, nên bản sửa không tới quầy cho tới
   khi có người tự tải lại.

   Cách làm: vài phút một lần (và mỗi lần quay lại thẻ app) hỏi máy chủ số
   bản đang cài (vagabond.phien_ban_app.hien_tai). Máy chủ mới hơn thì:
   - đang ở trang chủ, không có phiếu soạn dở: tự tải lại ngay;
   - đang làm dở một màn: báo, người dùng lưu xong việc rồi bấm tải lại.
     Không tự tải giữa chừng làm mất đơn đang bấm.
   Mỗi số bản chỉ tự tải MỘT lần trong một phiên thẻ: tải xong mà mã vẫn cũ
   (bộ nhớ đệm) thì chỉ báo, không tải lặp vô hạn.

   v854 (anh Việt 16/12/2026, chọn phương án A trên ảnh duyệt): thay dải cam
   "Hệ thống đã có bản app mới" bằng NÚT TẢI LẠI TRÒN trên đầu trang (chấm
   đỏ) và một BONG BÓNG chỉ vào nút: mấy điều mới, mấy việc của bộ phận mình.
   Bấm Xem mở bảng Bản mới: Có gì mới, Việc của bạn (theo bộ phận trên tài
   khoản), các bộ phận khác gọn một dòng đếm số, Xem các bản trước, nút Tải
   lại ngay dính đáy. Tải lại xong (hay tự tải ở trang chủ) bảng hiện MỘT lần
   với nút Đã đọc. Nội dung đọc từ mục `## vNNN` của so_tay/_phien-ban.md qua
   vagabond.phien_ban_app.ban_tin: một nguồn với sổ tay và tin phát hành.

   v903 (anh Việt 17/12/2026, sau deploy đợt v859-v874 không thấy gì):
   - Máy chưa đọc bản nào thì chỉ hỏi bản cuối (v874, bản sửa ngầm), thấy
     rỗng nên tính cả đợt là đã đọc, không báo gì. Nay hỏi cả đợt deploy
     chứa bản đang chạy (ban_tin dot=1).
   - Không tự mở bảng sau khi tải nữa: nút tròn và bong bóng NHẤP NHÁY dịu
     tới khi người dùng mở xem (máy đặt giảm chuyển động thì đứng yên, vẫn
     có vòng đỏ). Bấm vào thấy bản mới, dưới là Các bản trước. */

var BAN_MOI = { so: 0, luc: 0, dang: 0, tin: null, tinSo: 0, nap: 0 };
var BAN_MOI_NHIP = 5 * 60 * 1000;
var BM_KHOA_XEM = 'vgb_bm_da_xem';
/* Bản đã lên mà máy này chưa đọc (đợt deploy vừa rồi). */
var BM_CHUA = { so: 0, tin: null, phu: null };

/* THUẦN: máy chủ có bản mới hơn bản đang chạy không. */
function banMoiCanTai(dangChay, mayChu) {
  var a = parseInt(dangChay, 10), b = parseInt(mayChu, 10);
  return isFinite(a) && isFinite(b) && b > 0 && b > a;
}

function banMoiDaThu(so) {
  try { return sessionStorage.getItem('vgb_ban_moi') === String(so); } catch (e) { return false; }
}
function banMoiGhiThu(so) {
  try { sessionStorage.setItem('vgb_ban_moi', String(so)); } catch (e) { }
}
/* Bong bóng đã gọn lại (bấm Để sau, Đóng) cho số bản này trong phiên thẻ. */
function bmBbDaDong(so) {
  try { return sessionStorage.getItem('vgb_bm_bb') === String(so); } catch (e) { return false; }
}
function bmBbGhiDong(so) {
  try { sessionStorage.setItem('vgb_bm_bb', String(so)); } catch (e) { }
}
/* Đã mở bảng của số bản này trong phiên thẻ: nút thôi nhấp nháy. */
function bmDaMo(so) {
  try { return sessionStorage.getItem('vgb_bm_mo') === String(so); } catch (e) { return false; }
}
function bmGhiMo(so) {
  try { sessionStorage.setItem('vgb_bm_mo', String(so)); } catch (e) { }
  var n = document.getElementById('vgbBanMoiNut');
  if (n && n.classList) n.classList.remove('bmNhay');
  var b = document.getElementById('vgbBmBb');
  if (b && b.classList) b.classList.remove('bmNhay');
}
/* Số bản đang báo trên nút: máy chủ mới hơn (chưa tải) đứng trước. */
function bmSoBao() { return BAN_MOI.so || BM_CHUA.so || 0; }
/* Bản mới nhất người dùng đã đọc trên máy này (đọc trước khi tải cũng tính). */
function bmDaXem() {
  try { return parseInt(localStorage.getItem(BM_KHOA_XEM) || '0', 10) || 0; } catch (e) { return 0; }
}
function bmGhiXem(so) {
  so = parseInt(so, 10) || 0;
  if (so <= bmDaXem()) return;
  try { localStorage.setItem(BM_KHOA_XEM, String(so)); } catch (e) { }
}

/* THUẦN: đếm, gộp nội dung nhiều bản (đợt deploy gộp v838 tới v846). */
function bmGop(tin) {
  var ra = { moi: [], viec: {}, cacNhom: (tin && tin.cac_nhom) || [], nhom: (tin && tin.nhom) || '', so: [] };
  ra.cacNhom.forEach(function (n) { ra.viec[n] = []; });
  ((tin && tin.ban) || []).forEach(function (b) {
    ra.so.push(b.so);
    (b.moi || []).forEach(function (x) { ra.moi.push({ chu: x.chu, muc: x.muc || '', so: b.so }); });
    Object.keys(b.viec || {}).forEach(function (n) {
      if (!ra.viec[n]) { ra.viec[n] = []; ra.cacNhom.push(n); }
      (b.viec[n] || []).forEach(function (x) { ra.viec[n].push({ chu: x.chu, muc: x.muc || '', so: b.so }); });
    });
  });
  return ra;
}
function bmDemViec(g, nhom) { return (g.viec[nhom] || []).length; }
function bmCoNoiDung(g) {
  return g.moi.length > 0 || g.cacNhom.some(function (n) { return bmDemViec(g, n) > 0; });
}
/* THUẦN: câu ngắn trên bong bóng. kieu 'da_len': bản đã lên, chưa đọc. */
function bmCauBb(g, so, kieu) {
  var d = [];
  if (g.moi.length) d.push(g.moi.length + ' điều mới' + (g.moi[0] ? ', gồm ' + g.moi[0].chu.replace(/[.]$/, '') : ''));
  if (g.nhom) {
    var n = bmDemViec(g, g.nhom);
    d.push(n ? n + ' việc cho ' + g.nhom : 'Không có việc cho ' + g.nhom);
  } else {
    var co = g.cacNhom.filter(function (x) { return bmDemViec(g, x) > 0; }).length;
    if (co) d.push('Có việc cho ' + co + ' bộ phận');
  }
  var td = kieu === 'da_len' && g.so.length > 1 ? 'Đã lên ' + g.so.length + ' bản mới, tới v' + so : 'Bản mới v' + so + ' đã lên';
  return { tieuDe: td, dong: d };
}

/* Đứng ở trang chủ, không có phiếu soạn dở: tải lại không mất gì. */
function banMoiRanh() {
  if (!S || !S.stack || S.stack.length !== 1) return false;
  if (typeof scrHome !== 'function' || S.stack[0] !== scrHome) return false;
  return !(S.draft && (S.draft.items || []).length);
}

function banMoiTaiLai() {
  if (typeof sdLuuNgay === 'function') { try { sdLuuNgay(); } catch (e) { } }
  banMoiGhiThu(BAN_MOI.so);
  hardNav();
}

function bmBoPhan() { try { return (S && S.me && S.me.bo_phan) || ''; } catch (e) { return ''; } }

/* Hỏi nội dung bản tin. Gọi thẳng như hien_tai: lỗi phiên ở nhịp nền không
   được bật màn đăng nhập. */
async function bmGoi(ham, thamSo) {
  VGB_SO_GOI++;
  var q = Object.keys(thamSo).map(function (k) { return k + '=' + encodeURIComponent(thamSo[k] == null ? '' : thamSo[k]); }).join('&');
  var r = await fetch('/api/method/vagabond.phien_ban_app.' + ham + '?' + q,
    { credentials: 'same-origin', headers: { 'Accept': 'application/json' }, cache: 'no-store' });
  if (!r.ok) throw new Error('Chưa tải được bản tin, thử lại sau.');
  var j = await r.json();
  return j && j.message;
}
async function bmNapTin(tu, den, dot) {
  var q = { tu: tu, den: den, bo_phan: bmBoPhan() };
  if (dot) q.dot = 1;
  return bmGoi('ban_tin', q);
}

function bmIc(ten, co) { return typeof uiBSvg === 'function' ? uiBSvg(ten, co || 20) : ''; }

/* Nút tròn trên đầu trang. Gọi từ frame() mỗi lần vẽ đầu trang, và ngay khi
   biết có bản mới. Nút đứng trước nút Trang chủ, Trợ lý, Tài khoản. */
function banMoiGanNut(vh) {
  var so = bmSoBao();
  if (!vh || !so || !vh.querySelector) return null;
  var cu = vh.querySelector('#vgbBanMoiNut');
  if (cu) { bmNhanNut(cu, so); return cu; }
  var o = document.createElement('button');
  o.setAttribute('type', 'button');
  o.setAttribute('id', 'vgbBanMoiNut');
  bmNhanNut(o, so);
  /* v1006: mũi tên tròn nay là nút Tải lại của mọi màn, nên nút bản mới luôn là hình lấp lánh. */
  o.innerHTML = bmIc('sparkles', 22) + '<span class="bmCham"></span>';
  var truoc = null;
  ['#vgbHome', '#vgbTai', '#vgbTl', '#vgbAct', '#vgbAcc'].some(function (c) { truoc = vh.querySelector(c); return !!truoc; });
  if (truoc && truoc.parentNode === vh) vh.insertBefore(o, truoc); else vh.appendChild(o);
  o.onclick = function () { bmBamNut(); };
  return o;
}
function bmNhanNut(o, so) {
  o.setAttribute('class', 'ic bmNut' + (bmDaMo(so) ? '' : ' bmNhay'));
  o.setAttribute('aria-label', BAN_MOI.so ? 'Có bản mới v' + so + ', xem và tải lại' : 'Đã lên bản mới v' + so + ', bấm để xem');
}
/* Bấm nút tròn hay Xem trên bong bóng. */
function bmBamNut() {
  if (BAN_MOI.so) return bmMoBang('moi');
  if (BM_CHUA.so) return bmMoBang('da_len', BM_CHUA.tin, BM_CHUA.phu);
  return null;
}
/* Đã đọc tới bản đang báo: bỏ bong bóng và nút (máy chủ không mới hơn). */
function bmDonNut() {
  if (!BM_CHUA.so || bmDaXem() < BM_CHUA.so) return;
  BM_CHUA.so = 0; BM_CHUA.tin = null; BM_CHUA.phu = null;
  if (BAN_MOI.so) return;
  var b = document.getElementById('vgbBmBb'); if (b) b.remove();
  var n = document.getElementById('vgbBanMoiNut'); if (n) n.remove();
}
/* Gắn nút tròn vào đầu trang đang hiện. */
function bmGanDau() {
  bmCss();
  var goc = document.getElementById('vgb');
  var vh = goc && goc.querySelector ? goc.querySelector('.vh') : null;
  if (vh && !vh.querySelector('#vgbBanMoiNut')) {
    banMoiGanNut(vh);
    try { if (typeof uiB === 'function' && uiB()) uiBDauTrang(vh); } catch (e) { }
  }
}

function bmCss() {
  if (document.getElementById('bmCss')) return;
  var s = document.createElement('style');
  s.setAttribute('id', 'bmCss');
  s.textContent =
    'html:not(.ui-b) .vh .bmNut{position:relative;flex:none;background:linear-gradient(135deg,#2a2c6b,#3c7fa8);color:#fff;border:0;border-radius:50%}' +
    'html.ui-b .vh .ic.bmNut{order:4;color:#fff}' +
    'html.ui-b .vh .ic.bmNut::before{background:linear-gradient(135deg,#2a2c6b,#3c7fa8);border-color:transparent;box-shadow:0 6px 16px rgba(42,44,107,.35)}' +
    '.vh .bmNut .uii{stroke:#fff}' +
    '.vh .bmNut>.bmCham,html.ui-b .vh .ic.bmNut>.bmCham{position:absolute;top:1px;right:1px;width:12px;height:12px;border-radius:50%;background:#e5484d;border:2px solid #fff;box-sizing:border-box}' +
    /* v903: nhấp nháy dịu tới khi mở xem: vòng đỏ loang ra rồi tan, 1,8 giây
       một nhịp; máy đặt giảm chuyển động thì vòng đỏ đứng yên. */
    '@keyframes bmVong{0%{box-shadow:0 0 0 0 rgba(229,72,77,.55)}70%{box-shadow:0 0 0 10px rgba(229,72,77,0)}100%{box-shadow:0 0 0 0 rgba(229,72,77,0)}}' +
    '@keyframes bmSang{0%,100%{box-shadow:0 14px 40px rgba(20,24,60,.22),0 0 0 2px rgba(229,72,77,.15)}50%{box-shadow:0 14px 40px rgba(20,24,60,.22),0 0 0 4px rgba(229,72,77,.45)}}' +
    'html:not(.ui-b) .vh .bmNut.bmNhay,html.ui-b .vh .ic.bmNut.bmNhay::before{animation:bmVong 1.8s ease-out infinite}' +
    '.vh .bmNut.bmNhay>.bmCham{animation:bmCham 1.8s ease-in-out infinite}' +
    '@keyframes bmCham{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}' +
    '#vgbBmBb.bmNhay{animation:bmSang 1.8s ease-in-out infinite}' +
    '@media (prefers-reduced-motion:reduce){html:not(.ui-b) .vh .bmNut.bmNhay,html.ui-b .vh .ic.bmNut.bmNhay::before{animation:none!important;box-shadow:0 0 0 3px rgba(229,72,77,.55)}' +
      '.vh .bmNut.bmNhay>.bmCham{animation:none!important}#vgbBmBb.bmNhay{animation:none!important;box-shadow:0 14px 40px rgba(20,24,60,.22),0 0 0 3px rgba(229,72,77,.45)}}' +
    '#vgbBmBb{position:fixed;z-index:120;width:min(300px,calc(100vw - 20px));right:10px;background:#fff;border-radius:20px;padding:14px 16px 12px;' +
      'box-shadow:0 14px 40px rgba(20,24,60,.22);color:#16181d;font-size:14px;line-height:1.45}' +
    '#vgbBmBb:before{content:"";position:absolute;top:-7px;right:var(--bm-duoi,46px);width:16px;height:16px;background:#fff;transform:rotate(45deg);border-radius:3px}' +
    '#vgbBmBb .bmT{font-size:15px;font-weight:700;margin:0 36px 6px 0}' +
    '#vgbBmBb .bmD{color:#3b4050;margin:3px 0}' +
    '#vgbBmBb .bmK{display:flex;gap:8px;margin-top:10px}' +
    '#vgbBmBb .bmX{position:absolute;top:2px;right:2px;width:44px;height:44px;border:0;background:none;color:#8a90a0;display:flex;align-items:center;justify-content:center}' +
    '.bmBtn{min-height:44px;border-radius:999px;border:0;font:inherit;font-size:15px;font-weight:700;padding:0 16px;display:flex;align-items:center;justify-content:center;gap:8px}' +
    '.bmBtn.den{background:#16181d;color:#fff}.bmBtn.nhat{background:#eef1f7;color:#16181d}' +
    '.bmBtn.den .uii{stroke:#fff}' +
    '.bmB{background:#f6f7fb !important;padding:0 !important;display:flex;flex-direction:column}' +
    '.bmB .bmCu{overflow-y:auto;flex:1;min-height:0;padding-bottom:10px}' +
    '.bmB .bmDay{flex:none;background:#fff;border-top:1px solid #e8ebf2;display:flex;gap:10px;padding:10px 12px calc(env(safe-area-inset-bottom,0px) + 12px)}' +
    '.bmHero{margin:10px 10px 0;border-radius:22px;padding:14px 18px 16px;color:#fff;background-color:#2a2c6b;background-image:linear-gradient(135deg,#2a2c6b 0%,#33508c 60%,#3c7fa8 100%);position:relative}' +
    '.bmHero .bmS{font-size:13px;opacity:.88}.bmHero .bmTd{font-size:22px;font-weight:700;margin:2px 44px 4px 0}' +
    '.bmHero .bmX{position:absolute;top:6px;right:6px;width:44px;height:44px;border:0;background:none;color:#fff;display:flex;align-items:center;justify-content:center}' +
    '.bmHero .bmX .uii{stroke:#fff}' +
    '.bmSec{font-size:13px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#5a6070;padding:14px 18px 6px}' +
    '.bmC{background:#fff;border-radius:20px;margin:0 10px;padding:4px 0}' +
    '.bmR{display:flex;gap:12px;align-items:flex-start;padding:10px 16px;font-size:15px;line-height:1.45}' +
    '.bmR+.bmR{border-top:1px solid #f0f2f6}' +
    '.bmI{flex:none;width:34px;height:34px;border-radius:11px;background:#eef3fb;color:#2e5fa8;display:flex;align-items:center;justify-content:center}' +
    '.bmN{flex:none;width:26px;height:26px;border-radius:50%;background:#16181d;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:1px}' +
    '.bmL{color:#2e5fa8;font-weight:700;font-size:14px;display:inline-flex;align-items:center;min-height:44px;background:none;border:0;padding:0;font-family:inherit;text-align:left}' +
    '.bmV{font-size:13px;color:#5a6070;font-weight:600}' +
    '.bmChip{display:inline-flex;align-items:center;min-height:28px;padding:0 10px;border-radius:999px;font-size:13px;font-weight:700;white-space:nowrap;flex:none}' +
    '.bmChip.v{background:#fffbeb;border:1px solid #fde68a;color:#92400e}.bmChip.x{background:#ecfdf5;border:1px solid #a7f3d0;color:#047857}.bmChip.g{background:#f3f4f6;border:1px solid #e5e7eb;color:#374151}' +
    '.bmBP{display:flex;align-items:center;gap:10px;min-height:56px;width:100%;padding:6px 16px;font:inherit;font-size:15px;font-weight:700;background:none;border:0;text-align:left;color:#16181d}' +
    '.bmBP+.bmBP,.bmBPT+.bmBP{border-top:1px solid #f0f2f6}.bmBP .bmMo{color:#8a90a0;display:flex}' +
    '.bmBPT{padding:0 0 6px}' +
    '.bmRong{padding:12px 16px;font-size:15px;color:#5a6070}' +
    '.bmDs .bmDong{display:flex;gap:10px;align-items:flex-start;width:100%;min-height:56px;padding:12px 16px;background:none;border:0;text-align:left;font:inherit;color:#16181d}' +
    '.bmDs .bmDong+.bmDong{border-top:1px solid #f0f2f6}';
  document.head.appendChild(s);
}

/* Bong bóng chỉ vào nút. Một lần mỗi số bản trong phiên thẻ, tới khi bấm
   Xem, Tải lại hay gọn lại. */
function bmVeBb() {
  var cu = document.getElementById('vgbBmBb');
  var so = bmSoBao();
  if (!so || bmBbDaDong(so)) { if (cu) cu.remove(); return null; }
  var c;
  if (BAN_MOI.so) {
    c = BAN_MOI.tin ? bmCauBb(bmGop(BAN_MOI.tin), so) : { tieuDe: 'Có bản mới v' + so, dong: ['Lưu xong việc đang làm rồi tải lại để dùng bản mới.'] };
  } else {
    c = bmCauBb(bmGop(BM_CHUA.tin), so, 'da_len');
  }
  var b = cu || document.createElement('div');
  b.setAttribute('id', 'vgbBmBb');
  b.setAttribute('role', 'status');
  b.setAttribute('class', bmDaMo(so) ? '' : 'bmNhay');
  b.innerHTML = '<div class="bmT">' + h(c.tieuDe) + '</div>' +
    c.dong.map(function (d) { return '<div class="bmD">' + h(d) + '</div>'; }).join('') +
    (BAN_MOI.so
      ? '<div class="bmK"><button type="button" class="bmBtn nhat" data-bmbb="xem" style="flex:1">Xem</button>' +
        '<button type="button" class="bmBtn den" data-bmbb="tai" style="flex:1.4">Tải lại ngay</button></div>'
      : '<div class="bmK"><button type="button" class="bmBtn den" data-bmbb="xem" style="flex:1">Xem bản mới và các bản trước</button></div>') +
    '<button type="button" class="bmX" data-bmbb="dong" aria-label="Gọn lại">' + bmIc('x', 18) + '</button>';
  if (!cu) document.body.appendChild(b);
  b.onclick = function (e) {
    var t = e.target.closest('[data-bmbb]'); if (!t) return;
    var k = t.getAttribute('data-bmbb');
    bmBbGhiDong(so); b.remove();
    if (k === 'xem') bmBamNut();
    /* Codex #817: tải thẳng từ bong bóng KHÔNG tính đã đọc, để sau khi tải
       bảng Đã lên vẫn hiện Có gì mới và Việc của bạn. */
    if (k === 'tai') banMoiTaiLai();
  };
  bmDatBb();
  return b;
}
/* Đặt bong bóng ngay dưới nút tròn; màn không có nút thì ẩn. */
function bmDatBb() {
  var b = document.getElementById('vgbBmBb'), n = document.getElementById('vgbBanMoiNut');
  if (!b) return;
  if (!n || !n.getBoundingClientRect) { b.style.display = 'none'; return; }
  var r = n.getBoundingClientRect();
  b.style.display = '';
  b.style.top = (r.bottom + 12) + 'px';
  try { b.style.setProperty('--bm-duoi', Math.max(16, (window.innerWidth - 10 - (r.left + r.width / 2) - 8)) + 'px'); } catch (e) { }
}

/* Báo có bản mới khi đang làm dở: nút tròn + bong bóng. */
function banMoiBao() {
  bmGanDau();
  if (BAN_MOI.tinSo === BAN_MOI.so) { bmVeBb(); return; }
  if (BAN_MOI.nap === BAN_MOI.so) return;
  BAN_MOI.nap = BAN_MOI.so;
  var so = BAN_MOI.so;
  bmVeBb();
  bmNapTin(APPVER, so).then(function (t) {
    if (BAN_MOI.so !== so) return;
    BAN_MOI.tin = t; BAN_MOI.tinSo = so; bmVeBb();
  }).catch(function () { BAN_MOI.nap = 0; });
}

/* Gọi từ frame() sau khi vẽ đầu trang: gắn lại nút và đặt lại bong bóng. */
function banMoiSauKhung(vh) {
  if (!bmSoBao()) return;
  banMoiGanNut(vh);
  bmDatBb();
}

/* ---------- Bảng Bản mới (bottom sheet) ----------
   kieu: 'moi' (có bản mới, chưa tải), 'da_len' (vừa tải xong), 'xem' (mở từ
   màn Các bản đã lên). */
var BM_BANG = { mo: {} };

function bmHangMoi(x, nhieuBan) {
  return '<div class="bmR"><div class="bmI">' + bmIc('sparkles', 18) + '</div><div style="flex:1;min-width:0">' +
    (nhieuBan ? '<span class="bmV">v' + h(x.so) + ' · </span>' : '') + h(x.chu) +
    (x.muc ? '<br><button type="button" class="bmL" data-bmmuc="' + h(x.muc) + '">Xem hướng dẫn ›</button>' : '') + '</div></div>';
}
function bmHangViec(x, i, nhieuBan) {
  return '<div class="bmR"><div class="bmN">' + (i + 1) + '</div><div style="flex:1;min-width:0">' +
    (nhieuBan ? '<span class="bmV">v' + h(x.so) + ' · </span>' : '') + h(x.chu) +
    (x.muc ? '<br><button type="button" class="bmL" data-bmmuc="' + h(x.muc) + '">Xem hướng dẫn: ' + h(x.muc) + ' ›</button>' : '') + '</div></div>';
}
function bmChipViec(n) { return n ? '<span class="bmChip v">' + n + ' việc</span>' : '<span class="bmChip g">Không có việc</span>'; }

/* THUẦN (chỉ dựng chuỗi): thân bảng. */
function bmThanBang(g, kieu, tieuDe, phu, cuHtml) {
  var nhieu = g.so.length > 1;
  var s = '<div class="bmHero"><div class="bmS">' + h(phu) + '</div><div class="bmTd">' + h(tieuDe) + '</div>' +
    (kieu === 'moi' ? '<div style="font-size:14px;opacity:.92">Lưu xong việc đang làm rồi bấm Tải lại ngay.</div>' : '') +
    '<button type="button" class="bmX" data-bmb="dong" aria-label="Đóng">' + bmIc('x', 20) + '</button></div>';
  s += '<div class="bmSec">Có gì mới</div><div class="bmC">' +
    (g.moi.length ? g.moi.map(function (x) { return bmHangMoi(x, nhieu); }).join('') : '<div class="bmRong">Bản này sửa lỗi ngầm, không đổi thao tác.</div>') + '</div>';
  var khac = g.cacNhom.slice();
  if (g.nhom) {
    var v = g.viec[g.nhom] || [];
    s += '<div class="bmSec">Việc của bạn · ' + h(g.nhom) + '</div><div class="bmC">' +
      (v.length ? v.map(function (x, i) { return bmHangViec(x, i, nhieu); }).join('') : '<div class="bmRong">Bản này không có việc cho ' + h(g.nhom) + '.</div>') + '</div>';
    khac = khac.filter(function (n) { return n !== g.nhom; });
  }
  s += '<div class="bmSec">' + (g.nhom ? 'Bộ phận khác' : 'Việc các bộ phận') + '</div><div class="bmC">' +
    khac.map(function (n) {
      var ds = g.viec[n] || [], mo = !!BM_BANG.mo[n] && ds.length;
      return '<button type="button" class="bmBP" data-bmnhom="' + h(n) + '" aria-expanded="' + (mo ? 'true' : 'false') + '"' + (ds.length ? '' : ' disabled') + '>' +
        '<span style="flex:1">' + h(n) + '</span>' + bmChipViec(ds.length) +
        (ds.length ? '<span class="bmMo">' + bmIc(mo ? 'chevron-down' : 'chevron-right', 18) + '</span>' : '') + '</button>' +
        (mo ? '<div class="bmBPT">' + ds.map(function (x, i) { return bmHangViec(x, i, nhieu); }).join('') + '</div>' : '');
    }).join('') + '</div>';
  if (kieu !== 'xem') {
    s += '<div class="bmSec">Các bản trước</div><div class="bmC bmDs">' + (cuHtml || '<div class="bmRong">Đang tải các bản trước...</div>') + '</div>' +
      '<div style="text-align:center;padding:6px 0 0"><button type="button" class="bmL" data-bmb="cac_ban" style="font-size:15px;margin:0 auto">Xem tất cả các bản ›</button></div>';
  }
  return s;
}

/* THUẦN (chỉ dựng chuỗi): mục Các bản trước trong bảng, tối đa 8 bản cũ hơn
   bản cũ nhất đang xem. */
var BM_CU_TOI_DA = 8;
function bmCuHtml(ds, duoi, nhom) {
  var cu = (ds || []).filter(function (b) { return b.so < duoi; }).slice(0, BM_CU_TOI_DA);
  if (!cu.length) return '<div class="bmRong">Chưa có bản trước nào ghi Có gì mới.</div>';
  return cu.map(function (b) { return bmHangBan(b, nhom); }).join('');
}

function bmDayBang(kieu) {
  if (kieu === 'moi') return '<button type="button" class="bmBtn nhat" data-bmb="sau" style="flex:1">Để sau</button>' +
    '<button type="button" class="bmBtn den" data-bmb="tai" style="flex:1.6">' + bmIc('rotate-cw', 18) + 'Tải lại ngay</button>';
  return '<button type="button" class="bmBtn den" data-bmb="doc" style="flex:1">' + (kieu === 'da_len' ? 'Đã đọc' : 'Đóng') + '</button>';
}

/* Mở bảng. kieu 'xem' kèm tin của đúng một bản (từ màn Các bản đã lên). */
async function bmMoBang(kieu, tinSan, phuSan) {
  bmCss();
  var cuBang = document.getElementById('vgbBmBang'); if (cuBang) cuBang.remove();
  var bb = document.getElementById('vgbBmBb'); if (bb) { bmBbGhiDong(BAN_MOI.so); bb.remove(); }
  var so = kieu === 'moi' ? BAN_MOI.so : (tinSan && tinSan.ban && tinSan.ban[0] ? tinSan.ban[0].so : APPVER);
  var tin = tinSan || (kieu === 'moi' && BAN_MOI.tinSo === BAN_MOI.so ? BAN_MOI.tin : null);
  if (kieu !== 'xem') bmGhiMo(so);
  var cuHtml = '', cuDs = null;
  var ov = document.createElement('div');
  ov.className = 'sh';
  ov.setAttribute('id', 'vgbBmBang');
  ov.innerHTML = '<div class="shb bmB"><div class="bmCu"><div class="bmRong">Đang tải bản tin...</div></div><div class="bmDay">' + bmDayBang(kieu) + '</div></div>';
  document.body.appendChild(ov);
  var cuon = ov.querySelector('.bmCu');
  var tieuDe = kieu === 'moi' ? 'Bản mới v' + so : 'Đã lên bản v' + so;
  var phu = phuSan || (kieu === 'moi' ? 'Máy chủ đã có bản mới, máy này đang chạy v' + APPVER : 'Có gì mới và việc cần làm');
  var daVe = false;
  function ve() {
    daVe = true;
    var g = bmGop(tin);
    var b0 = tin && tin.ban && tin.ban[0];
    if (!phuSan && kieu === 'da_len' && b0 && b0.ngay) phu = 'Đã lên app ' + bmNgay(b0.ngay).replace(' ', ' lúc ');
    cuon.innerHTML = bmThanBang(g, kieu, tieuDe, phu, cuHtml);
  }
  /* Các bản trước: bản cũ hơn bản cũ nhất đang xem (bảng 'moi': từ bản đang chạy). */
  function napCu() {
    var g = bmGop(tin);
    var duoi = kieu === 'moi' ? parseInt(APPVER, 10) + 1 : (g.so.length ? Math.min.apply(null, g.so) : so);
    /* Codex #841: hỏi các bản dưới mốc, máy chủ tính khoảng từ mốc đó. */
    bmGoi('cac_ban', { n: BM_CU_TOI_DA, duoi: duoi, bo_phan: bmBoPhan() }).then(function (t) {
      cuDs = t || {};
      cuHtml = bmCuHtml(cuDs.ban, duoi, g.nhom);
      if (document.getElementById('vgbBmBang') === ov) ve();
    }).catch(function () {
      cuHtml = '<div class="bmRong">Chưa tải được các bản trước. Bấm Xem tất cả các bản để thử lại.</div>';
      if (document.getElementById('vgbBmBang') === ov) ve();
    });
  }
  function dong(daDoc) {
    ov.remove();
    if (daDoc) { bmGhiXem(so); bmDonNut(); }
    if (kieu === 'moi') { bmBbGhiDong(BAN_MOI.so); }
  }
  ov.onclick = function (e) {
    if (e.target === ov) { dong(daVe && kieu !== 'moi'); return; }
    var t = e.target.closest('[data-bmb],[data-bmnhom],[data-bmmuc],[data-bmso]');
    if (!t) return;
    if (t.hasAttribute('data-bmso')) {
      var sb = parseInt(t.getAttribute('data-bmso'), 10);
      var bc = ((cuDs && cuDs.ban) || []).filter(function (x) { return x.so === sb; })[0];
      if (!bc) return;
      dong(daVe && kieu !== 'moi');
      bmMoBang('xem', { ban: [bc], cac_nhom: cuDs.cac_nhom, nhom: cuDs.nhom }, bc.ngay ? 'Đã lên app ' + bmNgay(bc.ngay).replace(' ', ' lúc ') : 'Bản đã lên');
      return;
    }
    if (t.hasAttribute('data-bmnhom')) { var n = t.getAttribute('data-bmnhom'); BM_BANG.mo[n] = !BM_BANG.mo[n]; ve(); return; }
    if (t.hasAttribute('data-bmmuc')) { dong(true); bmMoMuc(t.getAttribute('data-bmmuc')); return; }
    var k = t.getAttribute('data-bmb');
    if (k === 'dong' || k === 'sau') { dong(daVe && (kieu !== 'moi' || k === 'dong')); return; }
    if (k === 'doc') { dong(true); return; }
    /* Chỉ tính đã đọc khi bảng đã hiện nội dung (người dùng đã thấy việc). */
    if (k === 'tai') { dong(!!daVe); banMoiTaiLai(); return; }
    if (k === 'cac_ban') { dong(true); go(scrBmCacBan); }
  };
  if (!tin) {
    try {
      tin = kieu === 'moi' ? await bmNapTin(APPVER, so) : await bmNapTin(so - 1, so);
      if (kieu === 'moi' && BAN_MOI.so === so) { BAN_MOI.tin = tin; BAN_MOI.tinSo = so; }
    } catch (er) {
      cuon.innerHTML = '<div class="bmRong">' + h((er && er.message) || 'Chưa tải được bản tin.') + ' Vẫn bấm Tải lại ngay được.</div>';
      return ov;
    }
  }
  ve();
  if (kieu !== 'xem') napCu();
  return ov;
}

/* Mở đúng mục sổ tay (50-so-tay.js). */
function bmMoMuc(ten) {
  try { if (typeof stMoMuc === 'function') { stMoMuc(ten); return; } } catch (e) { }
  go(scrSoTay);
}

/* Sau khi tải lại (hay mở app): các bản đã lên mà máy này chưa đọc thì gắn
   nút tròn và bong bóng nhấp nháy, tới khi người dùng mở bảng. Không tự mở
   bảng đè lên việc đang làm. Máy chưa đọc bản nào thì lấy cả đợt deploy
   chứa bản đang chạy (máy chủ tính theo giờ lên ở Patch Log). */
async function bmSauTai() {
  var cur = parseInt(APPVER, 10), da = bmDaXem();
  if (!cur || da >= cur) return 'da_doc';
  var tin;
  try { tin = da > 0 && da < cur ? await bmNapTin(da, cur) : await bmNapTin('', cur, 1); } catch (e) { return 'loi'; }
  var g = bmGop(tin);
  if (!bmCoNoiDung(g)) { bmGhiXem(cur); return 'rong'; }
  BM_CHUA.so = cur; BM_CHUA.tin = tin;
  BM_CHUA.phu = g.so.length > 1 ? 'Các bản v' + g.so[g.so.length - 1] + ' tới v' + cur : null;
  bmGanDau();
  bmVeBb();
  return 'bao';
}

/* ---------- Màn Các bản đã lên ---------- */
var BM_DS = { tin: null, loc: 'tat_ca', nhom: '', tim: '', khoang: '' };

/* THUẦN: 'YYYY-MM-DD HH:MM' -> 'dd/mm HH:MM'. */
function bmNgay(t) {
  var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}:\d{2})/.exec(t || '');
  return m ? m[3] + '/' + m[2] + ' ' + m[4] : '';
}
/* THUẦN: lọc danh sách bản theo chip trạng thái, bộ phận, khoảng ngày và ô tìm.
   khoang: '' mọi lúc, '7', '30' số ngày gần đây tính tới homNay (ms). */
function bmLocBan(ds, loc, nhom, tim, khoang, homNay) {
  var q = (tim || '').trim().toLowerCase();
  var moc = khoang ? (homNay || Date.now()) - parseInt(khoang, 10) * 86400000 : 0;
  return (ds || []).filter(function (b) {
    if (moc) {
      var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(b.ngay || '');
      if (!m || new Date(+m[1], +m[2] - 1, +m[3], 23, 59).getTime() < moc) return false;
    }
    var n = nhom ? ((b.viec || {})[nhom] || []).length : 0;
    if (loc === 'co_viec' && nhom && !n) return false;
    if (loc === 'co_viec' && !nhom && !Object.keys(b.viec || {}).some(function (k) { return (b.viec[k] || []).length; })) return false;
    if (!q) return true;
    var chu = ('v' + b.so + ' ' + (b.moi || []).map(function (x) { return x.chu; }).join(' ') + ' ' +
      Object.keys(b.viec || {}).map(function (k) { return (b.viec[k] || []).map(function (x) { return x.chu; }).join(' '); }).join(' ')).toLowerCase();
    return chu.indexOf(q) >= 0;
  });
}

async function scrBmCacBan() {
  bmCss();
  var conMan = vgbManNay(scrBmCacBan);
  frame('Các bản đã lên', '<div class="emp"><div class="e2">Đang tải các bản...</div></div>');
  var tin;
  try {
    tin = await bmGoi('cac_ban', { n: 30, bo_phan: bmBoPhan() });
  } catch (e) {
    if (!conMan()) return;
    var b0 = frame('Các bản đã lên', '<div class="emp"><div class="e2">' + h(errMsg(e)) + '</div><button class="btn" id="bmThuLai" style="margin-top:12px">Thử lại</button></div>');
    var tl = document.getElementById('bmThuLai'); if (tl) tl.onclick = function () { scrBmCacBan(); };
    return b0;
  }
  /* Người dùng đã sang màn khác trong lúc chờ: bỏ lượt vẽ, không ghi đè. */
  if (!conMan()) return;
  BM_DS.tin = tin;
  if (BM_DS.nhom === '' && BM_DS.tin && BM_DS.tin.nhom) BM_DS.nhom = BM_DS.tin.nhom;
  return bmVeDs();
}

function bmVeDs() {
  var tin = BM_DS.tin || { ban: [], cac_nhom: [] };
  var ds = tin.ban || [];
  var nhomChip = [['', 'Mọi bộ phận']].concat((tin.cac_nhom || []).map(function (n) { return [n, n]; }));
  var demCo = bmLocBan(ds, 'co_viec', BM_DS.nhom, '', BM_DS.khoang).length;
  var demTat = bmLocBan(ds, 'tat_ca', BM_DS.nhom, '', BM_DS.khoang).length;
  function hang(ds2, thuocTinh, cur) {
    return '<div class="chips">' + ds2.map(function (x) {
      return '<button type="button" class="chip' + (cur === x[0] ? ' on' : '') + '" aria-pressed="' + (cur === x[0] ? 'true' : 'false') + '" ' + thuocTinh + '="' + h(x[0]) + '">' + h(x[1]) + '</button>';
    }).join('') + '</div>';
  }
  var hang1 = hang([['tat_ca', 'Tất cả · ' + demTat], ['co_viec', 'Có việc · ' + demCo]], 'data-bmloc', BM_DS.loc);
  var hang2 = hang(nhomChip.map(function (x) { return [x[0], x[1] + (x[0] && x[0] === tin.nhom ? ' (bạn)' : '')]; }), 'data-bmnh', BM_DS.nhom);
  var hang3 = hang([['7', '7 ngày'], ['30', '30 ngày'], ['', 'Mọi lúc']], 'data-bmkh', BM_DS.khoang);
  var loc = bmLocBan(ds, BM_DS.loc, BM_DS.nhom, BM_DS.tim, BM_DS.khoang);
  var html = '<div class="srch"><span style="color:#98a2b3">&#128269;</span><input id="bmTim" placeholder="Tìm: gọi món, BC19, v837..." value="' + h(BM_DS.tim) + '"></div>' +
    '<div style="padding-bottom:10px">' + locGon([{ ten: 'Trạng thái', html: hang1 }, { ten: 'Bộ phận', html: hang2 }, { ten: 'Khoảng ngày', ngay: 1, html: hang3 }]) + '</div><div id="bmDsKq">' + bmDsHtml(loc) + '</div>';
  var body = frame('Các bản đã lên', html);
  var o = document.getElementById('bmTim');
  if (o) o.addEventListener('input', function () {
    BM_DS.tim = o.value;
    var k = document.getElementById('bmDsKq');
    if (k) k.innerHTML = bmDsHtml(bmLocBan(ds, BM_DS.loc, BM_DS.nhom, BM_DS.tim, BM_DS.khoang));
  });
  if (body) body.onclick = function (e) {
    var c = e.target.closest('[data-bmloc],[data-bmnh],[data-bmkh],[data-bmso],[data-bmbo]');
    if (!c) return;
    if (c.hasAttribute('data-bmloc')) { BM_DS.loc = c.getAttribute('data-bmloc'); bmVeDs(); return; }
    if (c.hasAttribute('data-bmkh')) { BM_DS.khoang = c.getAttribute('data-bmkh'); bmVeDs(); return; }
    if (c.hasAttribute('data-bmnh')) { BM_DS.nhom = c.getAttribute('data-bmnh'); bmVeDs(); return; }
    if (c.hasAttribute('data-bmbo')) { BM_DS.loc = 'tat_ca'; BM_DS.tim = ''; BM_DS.khoang = ''; bmVeDs(); return; }
    var so = parseInt(c.getAttribute('data-bmso'), 10);
    var b = ds.filter(function (x) { return x.so === so; })[0];
    if (b) bmMoBang('xem', { ban: [b], cac_nhom: tin.cac_nhom, nhom: BM_DS.nhom || tin.nhom }, b.ngay ? 'Đã lên app ' + bmNgay(b.ngay).replace(' ', ' lúc ') : 'Bản đã lên');
  };
  return body;
}

/* Một dòng bản trong danh sách (màn Các bản đã lên, mục Các bản trước). */
function bmHangBan(b, nhom) {
  var n = nhom ? ((b.viec || {})[nhom] || []).length :
    Object.keys(b.viec || {}).reduce(function (t, k) { return t + (b.viec[k] || []).length; }, 0);
  var tom = (b.moi || []).slice(0, 2).map(function (x) { return x.chu.replace(/[.]$/, ''); }).join(', ') +
    ((b.moi || []).length > 2 ? ' và ' + ((b.moi || []).length - 2) + ' điều nữa' : '');
  return '<button type="button" class="bmDong" data-bmso="' + b.so + '"><div style="flex:1;min-width:0">' +
    '<div style="font-size:15px;font-weight:700">v' + b.so + (b.ngay ? ' <span class="bmV">· ' + h(bmNgay(b.ngay)) + '</span>' : '') + '</div>' +
    '<div style="font-size:14px;color:#3b4050;line-height:1.4">' + h(tom) + '</div></div>' + bmChipViec(n) + '</button>';
}

function bmDsHtml(loc) {
  if (!loc.length) {
    return '<div class="emp"><div class="e2">' + (BM_DS.tim || BM_DS.loc !== 'tat_ca' || BM_DS.khoang ? 'Không có bản nào khớp bộ lọc.' : 'Chưa có bản nào ghi Có gì mới.') + '</div>' +
      (BM_DS.tim || BM_DS.loc !== 'tat_ca' || BM_DS.khoang ? '<button class="btn gh" data-bmbo="1" style="margin-top:10px">Bỏ lọc</button>' : '') + '</div>';
  }
  return '<div class="bmC bmDs" style="margin:6px 12px 14px">' + loc.map(function (b) { return bmHangBan(b, BM_DS.nhom); }).join('') + '</div>';
}

/* Quyết định sau khi biết số bản máy chủ. Trả về việc đã làm, để kiểm thử. */
function banMoiXuLy(mayChu) {
  if (!banMoiCanTai(APPVER, mayChu)) return 'giu';
  var so = parseInt(mayChu, 10);
  if (so !== BAN_MOI.so) { BAN_MOI.so = so; BAN_MOI.tin = null; BAN_MOI.tinSo = 0; BAN_MOI.nap = 0; }
  if (banMoiRanh() && !banMoiDaThu(BAN_MOI.so)) { banMoiTaiLai(); return 'tai'; }
  banMoiBao();
  return 'bao';
}

async function banMoiKiem(ep) {
  if (BAN_MOI.dang || document.hidden) return;
  if (!ep && Date.now() - BAN_MOI.luc < BAN_MOI_NHIP) {
    /* Đã biết có bản mới thì mỗi nhịp xem lại đã về trang chủ chưa. */
    if (BAN_MOI.so) banMoiXuLy(BAN_MOI.so);
    else bmSauTaiNhip();
    return;
  }
  BAN_MOI.dang = 1;
  BAN_MOI.luc = Date.now();
  try {
    /* Gọi thẳng, không qua api(): lỗi phiên ở nhịp nền không được bật màn
       đăng nhập giữa lúc người dùng đang làm. */
    var r = await fetch('/api/method/vagabond.phien_ban_app.hien_tai?t=' + Date.now(),
      { credentials: 'same-origin', headers: { 'Accept': 'application/json' }, cache: 'no-store' });
    if (r.ok) {
      var j = await r.json();
      if (banMoiXuLy(j && j.message && j.message.appver) === 'giu') bmSauTaiNhip();
    }
  } catch (e) { /* mất mạng: nhịp sau hỏi lại */ }
  BAN_MOI.dang = 0;
}

/* Báo bản đã lên chỉ khi đã đăng nhập. */
var BM_SAU_TAI = { xong: 0, dang: 0 };
function bmSauTaiNhip() {
  if (BM_SAU_TAI.xong || BM_SAU_TAI.dang) return;
  if (!S || !S.user || S.user === 'Guest') return;
  BM_SAU_TAI.dang = 1;
  /* Codex #817: chỉ xong khi đã xử lý thật (báo, rỗng, đã đọc). Lỗi mạng
     thì nhịp sau thử lại. */
  bmSauTai().then(function (k) { if (k !== 'loi') BM_SAU_TAI.xong = 1; BM_SAU_TAI.dang = 0; })
    .catch(function () { BM_SAU_TAI.dang = 0; });
}

if (typeof document !== 'undefined' && document.addEventListener) {
  setInterval(function () { banMoiKiem(0); }, 60 * 1000);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) banMoiKiem(0); });
  if (typeof window !== 'undefined' && window.addEventListener) window.addEventListener('resize', function () { try { bmDatBb(); } catch (e) { } });
  /* Mở app xong ít giây thì xem có bản vừa lên mà máy này chưa đọc. */
  setTimeout(function () { try { banMoiKiem(1); } catch (e) { } }, 4000);
}
