# Luật riêng của trang khách

Áp cho trang khách: `vagabond/public/web_vue/` (banh, kho, trang, si), `vagabond/public/web_order/`, `vagabond/www/`, `vagabond/trang/`. Không đặt AGENTS.md trong `vagabond/www/`, vì Frappe phát mọi tệp trong thư mục đó thành trang web công khai.

- Trang đặt bánh của khách là thevagabondpatisserie.com, mỗi màn một địa chỉ gọn (/in-store, /dat-truoc...). Không viết link /banh hay /banh# (anh Việt 24/11, nhắc lại 29/12/2026); link cũ do ten_mien.chuyen_ten_mien chuyển. app.thevagabondpatisserie.com/banh không phải trang khách.
- chay.py KHÔNG gồm các bộ kiểm riêng của trang khách mà CI có (bài học v663). Sửa trang khách thì chạy thêm:
  ```
  node cong_cu/kiem_web_vue_dom.cjs
  python3 cong_cu/ra_nut_web.py
  python3 cong_cu/ma_bam_web_vue.py
  ```
  Lệnh cuối đóng lại mã băm trang. Chạy sau mỗi lần sửa tệp trang, kể cả vòng sửa cuối.
- Chuẩn màn hình và nút theo [2b](/vagabond/public/js/bep/AGENTS.md), nghiệm thu theo [2c](/docs/van-hanh-agent/nghiem-thu-va-ra.md). Chụp ảnh bằng Playwright ở 390 px và mở ảnh ra nhìn trước khi bàn giao.
- Lỗi hiển thị anh Việt chụp trên site thật: đọc computed style của phần tử lỗi và một phần tử đẹp cạnh bên trên site thật rồi so (bài học v636).
- Thêm chế độ mới cho một màn: rà mọi v-if, điều kiện ẩn theo biến chế độ (bài học v663).
- Bộ tự kiểm SEO (v716): `node cong_cu/kiem_seo.cjs --goc <địa chỉ> --che-do pr|ngay --dich <thư mục>` đọc từng trang như Googlebot, Bingbot và như khách 390 px. Job `bench` chạy nó trên site preview của CI và trượt khi một trang đang đạt bị tụt so với mốc `cong_cu/seo/moc_preview.json`; workflow "Tu kiem SEO hang ngay" chạy trên site thật mỗi sáng. Ngưỡng, danh sách trang, lỗi đã biết sửa ở `cong_cu/seo/cau_hinh.json`. Cố ý đổi một trang làm mốc cũ sai thì lấy `seo/moc.json` trong artifact của job `bench` chép đè tệp mốc.
- Phông trang khách (anh Việt 24/11 và 29/12/2026): chữ đọc, ô nhập, giá dùng Qualy (`--qualy`); tiêu đề, tên dùng Vagabond Sans; phông hệ thống (`--sans`) chỉ cho nhãn và nút IN HOA. Nút lấy hình từ `banh/nut-ve-tinh.css`, không tự vẽ kiểu nút riêng cho một trang. Nút nhận mã qua Zalo và WhatsApp giống nhau, không gắn logo. `cong_cu/ra_nut_web.py` đo phông ở trang Bánh sỉ, Bảng giá sỉ (JS_PHONG).
- Màu trang khách (anh Việt 31/12/2026): giữ nền đen, kể cả trang quét QR trên bàn. Không đặt miếng nền trắng lên ảnh món (ô số lượng, nhãn). Ly đá, ly nóng ghi bằng chữ "Đá", "Nóng", không dùng hình bông tuyết, ngọn lửa.
