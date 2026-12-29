/* v1187: thu nhỏ ảnh NGAY TRÊN MÁY trước khi tải lên trình biên tập web (29/12/2026).
   Sáng 29/12 chín ảnh gốc tải lên cùng lúc, mỗi ảnh giữ máy chủ 3 tới 61 giây. Máy chủ
   (anh_web.thu_nho_anh) vẫn thu về cạnh 1600 như cũ, nên gửi ảnh gốc chỉ tốn đường truyền.
   Không thu được (trình duyệt cũ, ảnh lạ) thì trả nguyên tệp, máy chủ kiểm và báo lỗi như trước. */
(function () {
  'use strict';
  const CANH = 1600, NHE = 500 * 1024; /* cùng ngưỡng với anh_web.py */

  function docAnh(f) {
    return new Promise((xong, hong) => {
      /* Thẻ img tự xoay ảnh điện thoại theo EXIF. */
      const u = URL.createObjectURL(f), anh = new Image();
      anh.onload = () => { URL.revokeObjectURL(u); xong(anh); };
      anh.onerror = () => { URL.revokeObjectURL(u); hong(new Error('anh')); };
      anh.src = u;
    });
  }
  function coNenTrong(cx, w, h) {
    const d = cx.getImageData(0, 0, w, h).data;
    for (let i = 3; i < d.length; i += 4) if (d[i] < 255) return true;
    return false;
  }
  async function thuNho(f) {
    if (!f || !(f.size > NHE) || !/^image\/(png|jpeg|webp)$/.test(f.type || '')) return f;
    try {
      const anh = await docAnh(f);
      const rong = anh.naturalWidth, cao = anh.naturalHeight;
      if (!rong || !cao) return f;
      const t = Math.min(1, CANH / Math.max(rong, cao));
      const w = Math.max(1, Math.round(rong * t)), h = Math.max(1, Math.round(cao * t));
      const bang = document.createElement('canvas'); bang.width = w; bang.height = h;
      const cx = bang.getContext('2d'); cx.imageSmoothingQuality = 'high';
      cx.drawImage(anh, 0, 0, w, h);
      /* Logo, ảnh tách nền giữ PNG để không thành nền đen. */
      const trong = f.type !== 'image/jpeg' && coNenTrong(cx, w, h);
      const kieu = trong ? 'image/png' : 'image/jpeg';
      const b = await new Promise(r => bang.toBlob(r, kieu, 0.9));
      if (!b || b.type !== kieu || b.size >= f.size) return f;
      return new File([b], String(f.name || 'anh').replace(/\.[^.]*$/, '') + (trong ? '.png' : '.jpg'), {type: kieu});
    } catch (_) { return f; }
  }
  window.VgbAnhNho = {thuNho};
}());
