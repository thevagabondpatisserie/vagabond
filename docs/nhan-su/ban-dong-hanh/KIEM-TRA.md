# Mở bản xem

Mở `bang-xem.html` bằng trình duyệt, trực tiếp qua `file://` hoặc máy chủ tĩnh.
Cần mạng để nạp three.js từ CDN. Bản xem không nối ERP.

## Tham số hash

`bang-xem.html#nv=meo-muop&dang=chao&cap=3&goc=90`

- `nv`: mã nhân vật trong README.
- `dang`: `chao`, `vuon-vai`, `ngu`.
- `cap`: `1`, `2`, `3`.
- `goc`: số độ; 0 trước, 90 bên, 180 sau, 270 bên còn lại.
- Mã và góc hợp lệ khóa xoay, nhún và cuộn tới thẻ. Đổi hash cần tải lại trang.
- Khung đầu sẵn sàng: `document.documentElement.dataset.sanSang === "1"`.
- Góc đã vẽ: `canvas.dataset.goc` (độ).

## Lệnh kiểm và chụp

Chạy từ gốc repo, dùng Node và Playwright/Chromium đã có sẵn, không cài gói:

```sh
node docs/nhan-su/ban-dong-hanh/kiem-hinh.cjs
node docs/nhan-su/ban-dong-hanh/chup-anh.cjs
```

Lệnh đầu kiểm hình học; thêm `--luoi` để in trước, bên, sau của cả tám nhân vật ở ba dáng,
kiểm biên khung của 72 biến thể mỗi 5 độ. Đây là kiểm hình học, không thay ảnh WebGL.
Lệnh sau chụp `anh-xem-390.png` và `meo-muop-goc-{0,90,180,270}.png`.
