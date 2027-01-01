/* ---------- v727 Hàng chip lướt ngang bằng chuột và nút mũi tên (Felix, 07/12/2026) ----------
   Mọi hàng chip lọc dùng lớp .cuon-ngang (Hoá đơn hôm nay, Vận đơn, Doanh số, Bill quầy,
   Khách, Nhân sự...) giấu thanh cuộn cho gọn (v618). Trên điện thoại vuốt ngang được (v723),
   nhưng trên máy tính chuột không vuốt được nên các chip phía sau bị che (ảnh màn hoá đơn
   quầy 06/12: chip "Trả: ..." khuất mép phải).

   Phần này gắn cho MỌI hàng .cuon-ngang đang tràn:
     1. nút tròn › ở mép phải khi còn chip bị che bên phải, ‹ ở mép trái khi đã lướt sang;
        mỗi lần bấm lướt gần một khung. Nút dính mép (position:sticky) nên nằm ngay trong
        hàng, không đổi cấu trúc thẻ cha (luật ui-b :has(> .lochang) vẫn đúng);
     2. lăn chuột dọc trên hàng thì hàng lướt ngang (chỉ khi hàng còn lướt được về phía đó,
        hết hàng thì trang cuộn như thường);
     3. kéo chuột trên hàng cũng lướt; lần nhả chuột sau khi kéo không tính là bấm chip.
   Hàng không tràn thì không có mũi tên. Điện thoại, iPad vuốt bằng ngón tay, không có mũi tên (v1374).
   Kiểm: vagabond/khung/kiem_thu/thu_cuon_ngang_727.py (phép thuần) và
   cong_cu/ui_b/kich_ban_727_cuon_ngang.cjs (Chromium có CSS). */

/* THUẦN: hàng có tràn không, và còn chip bị che bên trái, bên phải không (lệch 2 điểm cho
   phép làm tròn của trình duyệt ở màn có tỉ lệ điểm ảnh lẻ). */
function cnTrangThai(trai, rong, khung) {
  var tran = rong > khung + 2;
  return { tran: tran, trai: tran && trai > 2, phai: tran && trai + khung < rong - 2 };
}

/* THUẦN: mỗi lần bấm mũi tên lướt gần một khung, chừa một chip cuối để người xem không mất chỗ. */
function cnBuoc(khung) {
  return Math.max(120, Math.round(khung * 0.8));
}

/* THUẦN: bánh xe chuột: số điểm cần lướt ngang, 0 là để trang tự cuộn (hết hàng về phía đó,
   hoặc người dùng đã lăn ngang sẵn bằng touchpad). */
function cnLanChuot(dx, dy, trai, rong, khung) {
  if (Math.abs(dx) >= Math.abs(dy)) return 0;
  var tt = cnTrangThai(trai, rong, khung);
  if (dy > 0 && !tt.phai) return 0;
  if (dy < 0 && !tt.trai) return 0;
  return dy;
}

var CN_CSS = '.cn-mui{position:sticky;z-index:3;flex:0 0 auto;align-self:center;display:none;align-items:center;justify-content:center;' +
  'width:44px;height:44px;min-width:44px;border-radius:50%;border:1.5px solid #d7dce5;background:#fff;color:#0B7C93;font-size:22px;' +
  'font-weight:800;line-height:1;padding:0;cursor:pointer;box-shadow:0 2px 8px rgba(15,23,42,.18);font-family:inherit}' +
  '.cn-mui:focus-visible{outline:3px solid #52d8f0;outline-offset:1px}' +
  '.cn-trai{left:0;order:-1;margin-right:-6px}.cn-phai{right:0;order:9999;margin-left:auto}' +
  '.cn-co-trai>.cn-trai,.cn-co-phai>.cn-phai{display:inline-flex}' +
  /* v1374: máy cảm ứng vuốt được sẵn, nút tròn 44 điểm chỉ che mất chip ở mép (ảnh anh Việt 01/01/2027). Bỏ nút, mép còn
     chip khuất thì mờ dần. */
  '@media (hover:none) and (pointer:coarse){#vgb .cuon-ngang>.cn-mui,.cuon-ngang>.cn-mui{display:none!important}' +
  '.cuon-ngang.cn-co-phai{-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 22px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 22px),transparent)}' +
  '.cuon-ngang.cn-co-trai{-webkit-mask-image:linear-gradient(90deg,transparent,#000 22px);mask-image:linear-gradient(90deg,transparent,#000 22px)}' +
  '.cuon-ngang.cn-co-trai.cn-co-phai{-webkit-mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent);mask-image:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent)}}' +
  '.cuon-ngang.cn-dang-keo{cursor:grabbing;user-select:none}.cuon-ngang.cn-dang-keo *{cursor:grabbing}';

/* Mép dính của position:sticky tính từ mép trong lớp đệm của hàng, nên hàng có padding thì
   chip lọt qua khe giữa nút và mép hàng. Kéo nút ra đúng bằng lớp đệm. */
function cnDatMep(hang) {
  var cs = getComputedStyle(hang);
  var t = hang.querySelector(':scope > .cn-trai'), p = hang.querySelector(':scope > .cn-phai');
  if (t) t.style.left = (-parseFloat(cs.paddingLeft) || 0) + 'px';
  if (p) p.style.right = (-parseFloat(cs.paddingRight) || 0) + 'px';
}

function cnVe(hang) {
  var tt = cnTrangThai(hang.scrollLeft, hang.scrollWidth, hang.clientWidth);
  hang.classList.toggle('cn-co-trai', tt.trai);
  hang.classList.toggle('cn-co-phai', tt.phai);
  cnDatMep(hang);
}

function cnNut(huong) {
  var b = document.createElement('button');
  b.type = 'button';
  b.className = 'cn-mui cn-' + (huong < 0 ? 'trai' : 'phai');
  b.setAttribute('data-cnmui', String(huong));
  b.setAttribute('aria-label', huong < 0 ? 'Xem chip phía trước' : 'Xem chip phía sau');
  b.textContent = huong < 0 ? '‹' : '›';
  return b;
}

function cnGan(hang) {
  if (hang.getAttribute('data-cn')) {
    /* Màn vẽ lại riêng phần chip trong hàng (innerHTML) thì hai nút mất: gắn lại. */
    if (!hang.querySelector(':scope > [data-cnmui]')) { hang.insertBefore(cnNut(-1), hang.firstChild); hang.appendChild(cnNut(1)); }
    return cnVe(hang);
  }
  /* Hàng chưa tràn (hoặc đang ẩn, display:contents) thì chưa gắn gì; lần vẽ sau xét lại. */
  if (!(hang.clientWidth > 0) || hang.scrollWidth <= hang.clientWidth + 2) return;
  hang.setAttribute('data-cn', '1');
  hang.insertBefore(cnNut(-1), hang.firstChild);
  hang.appendChild(cnNut(1));
  hang.addEventListener('scroll', function () { cnVe(hang); }, { passive: true });
  hang.addEventListener('click', function (e) {
    var m = e.target.closest && e.target.closest('[data-cnmui]');
    if (!m || m.parentNode !== hang) return;
    e.stopPropagation();
    e.preventDefault();
    var buoc = cnBuoc(hang.clientWidth) * Number(m.getAttribute('data-cnmui'));
    try { hang.scrollBy({ left: buoc, behavior: 'smooth' }); } catch (er) { hang.scrollLeft += buoc; }
  });
  hang.addEventListener('wheel', function (e) {
    var d = cnLanChuot(e.deltaX, e.deltaY, hang.scrollLeft, hang.scrollWidth, hang.clientWidth);
    if (!d) return;
    e.preventDefault();
    hang.scrollLeft += d;
  }, { passive: false });
  /* Kéo bằng chuột (bút và ngón tay đã có vuốt sẵn của trình duyệt). */
  var keo = null;
  hang.addEventListener('pointerdown', function (e) {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    keo = { x: e.clientX, trai: hang.scrollLeft, da: false };
  });
  hang.addEventListener('pointermove', function (e) {
    if (!keo) return;
    var dx = e.clientX - keo.x;
    if (!keo.da && Math.abs(dx) < 6) return;
    keo.da = true;
    hang.classList.add('cn-dang-keo');
    hang.scrollLeft = keo.trai - dx;
  });
  function tha() {
    if (!keo) return;
    var daKeo = keo.da;
    keo = null;
    hang.classList.remove('cn-dang-keo');
    if (daKeo) hang.setAttribute('data-cnvuakeo', '1');
  }
  hang.addEventListener('pointerup', tha);
  hang.addEventListener('pointerleave', tha);
  /* Nhả chuột sau khi kéo thì trình duyệt vẫn phát click lên chip dưới con trỏ: chặn đúng
     một click đó, ở pha bắt, trước khi màn (b.onclick) đọc được. */
  hang.addEventListener('click', function (e) {
    if (!hang.getAttribute('data-cnvuakeo')) return;
    hang.removeAttribute('data-cnvuakeo');
    e.stopPropagation();
    e.preventDefault();
  }, true);
  cnVe(hang);
}

var CN_HEN = 0;
function cnQuet() {
  CN_HEN = 0;
  var ds = document.querySelectorAll('.cuon-ngang');
  for (var i = 0; i < ds.length; i++) cnGan(ds[i]);
}
function cnHen() {
  if (CN_HEN) return;
  CN_HEN = (window.requestAnimationFrame || function (f) { return setTimeout(f, 16); })(cnQuet);
}

(function cnKhoiDong() {
  if (typeof document === 'undefined' || !document.head) return;
  var s = document.createElement('style'); s.id = 'cn-css'; s.textContent = CN_CSS; document.head.appendChild(s);
  if (typeof MutationObserver !== 'undefined' && document.body) {
    new MutationObserver(function (ds) {
      for (var i = 0; i < ds.length; i++) {
        /* Bỏ qua chính hai nút mũi tên vừa gắn, kẻo quét lặp vô hạn. */
        var n = ds[i].addedNodes;
        for (var j = 0; j < n.length; j++) if (!(n[j].classList && n[j].classList.contains('cn-mui'))) return cnHen();
      }
    }).observe(document.body, { childList: true, subtree: true });
  }
  window.addEventListener('resize', cnHen);
  cnHen();
})();
