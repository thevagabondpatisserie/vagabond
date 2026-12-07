/* v728: trang Blog. Trang đọc được trọn khi tắt JavaScript; tệp này chỉ thêm ba việc nhỏ:
   - hàng chip chủ đề kéo ngang được bằng chuột (điện thoại đã lướt được bằng tay);
   - nút Chép liên kết chép đường dẫn bài, đổi chữ thành "Đã chép liên kết" một lúc;
   - nút Chia sẻ Zalo mở hộp chia sẻ của Zalo (link sẵn trong href, tắt JS vẫn chạy). */
(function () {
  'use strict';
  document.querySelectorAll('.hang-chip').forEach(function (g) {
    var x0 = 0, l0 = 0, dang = false, da = false;
    g.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || g.scrollWidth <= g.clientWidth) return;
      dang = true; da = false; x0 = e.clientX; l0 = g.scrollLeft;
    });
    window.addEventListener('pointermove', function (e) {
      if (!dang) return;
      var d = e.clientX - x0;
      if (Math.abs(d) > 4) { da = true; g.classList.add('keo'); }
      g.scrollLeft = l0 - d;
    });
    window.addEventListener('pointerup', function () { dang = false; g.classList.remove('keo'); });
    /* Vừa kéo xong thì không coi là bấm vào chip. */
    g.addEventListener('click', function (e) { if (da) { e.preventDefault(); da = false; } }, true);
    var on = g.querySelector('.dang');
    /* Chip đang chọn nằm khuất bên phải thì cuộn tới; đã thấy thì để yên (không cắt mép chip đầu). */
    if (on && g.scrollWidth > g.clientWidth) {
      var x = on.getBoundingClientRect().left - g.getBoundingClientRect().left;
      if (x + on.offsetWidth > g.clientWidth) g.scrollLeft += x - 16;
    }
  });
  document.querySelectorAll('[data-chep]').forEach(function (b) {
    var goc = b.textContent;
    b.addEventListener('click', function () {
      var u = b.getAttribute('data-chep');
      var xong = function () { b.textContent = b.getAttribute('data-da-chep') || goc; setTimeout(function () { b.textContent = goc; }, 2000); };
      /* Trình duyệt không cho chép thì hiện đường dẫn ngay trên nút để khách tự chép (không mở hộp thoại). */
      var hien = function () { b.textContent = u; };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(xong, hien);
      else hien();
    });
  });
})();
