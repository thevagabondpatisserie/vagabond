# Mẫu giấy tờ A4 mới của The Vagabond (đề xuất, chờ anh Việt chọn)

Ngày 31/12/2026 anh Việt muốn làm lại toàn bộ giấy tờ của The Vagabond (đơn đặt hàng, giấy đề nghị thanh toán và các bản in khác) cho có nhận diện riêng. Bước này chỉ ra mẫu, chưa đổi bản in nào trong app. Mọi tên nhà cung cấp, số chứng từ, số tài khoản, số tiền trong ảnh là số liệu giả.

| Mẫu | Ý | Đi cặp với hoá đơn in nhiệt |
|---|---|---|
| 1. Tên hiệu | Chữ VAGABOND cắt từ logo phủ ngang trang, dải xanh chứa tổng tiền | Hướng 2 |
| 2. Ký tự | Chữ VAGABOND xếp bằng ký tự, phông đều cột, kẻ đứt | Hướng 1, anh Việt đã chọn cho hoá đơn in nhiệt ngày 31/12/2026 |
| 3. Khối chữ | Tên giấy cỡ rất lớn đè lên cột xanh, thông tin xếp cột trái | Chưa có |
| 4. Giấy xanh | Cả trang xanh, hành tinh chấm, dải đen chứa tổng tiền | Hướng 3 |

![Mẫu 1](mau-1.jpg)
![Mẫu 2](mau-2.jpg)
![Mẫu 3](mau-3.jpg)
![Mẫu 4](mau-4.jpg)

## Luật chung cho cả bốn mẫu
- Logo lấy đúng tệp `vagabond/public/images/logo-den.svg`, không vẽ lại.
- Màu: xanh #4FDCF2, đen #101214, trắng. Không chữ trắng trên xanh.
- Tổng tiền là chữ to nhất phần dưới. Kẻ ngang chia khối, không kẻ ô kín.
- Giữ đủ thông tin đang in: pháp nhân, mã số thuế, song ngữ, nhãn hiệu, xuất xứ, quy cách, dòng thuế, nội dung chuyển khoản, ba ô ký của giấy đề nghị.

`mau_a4.py` và `chup.cjs` là mã dựng ảnh mẫu, không chạy trong app. Dựng lại: cài `@fontsource/ibm-plex-mono`, trỏ `PHONG_NPM` tới thư mục `node_modules/@fontsource`, máy có phông Inter Display và Playwright, rồi chạy `python3 mau_a4.py <thư mục ra> ABCD 2`.

## Đã thử
- In đen trắng: cả bốn mẫu vẫn đọc được. Mẫu 4 tốn mực nhất vì cả trang xanh và dải đen.
- Đơn 25 dòng: cả bốn mẫu đều tràn trang đầu. Mẫu ảnh chỉ dựng cho một trang; bản thật phải có đầu trang gọn cho trang 2 trở đi, lặp lại đầu bảng, tổng tiền và ô ký nằm ở trang cuối.

## Mẫu 3 bản sửa (sau góp ý của Codex)
![Bản điện tử](mau-3-dien-tu.jpg)
![Bản in](mau-3-ban-in.jpg)
![Đơn hai trang](mau-3-dien-tu-hai-trang.jpg)

- Anh Việt góp ý 31/12/2026: chữ bé, mảng xanh in ra sẽ đen. Tên hàng nay 12 pt, quy cách 10,5 pt, chữ nhỏ nhất 9 pt. Có hai bản: điện tử có khối xanh, bản in nền trắng một vạch đen.

- Nằm trọn vùng in 180 x 267 mm theo lề 15 mm đã chốt trong `vagabond/mau_in/le_in.py`.
- Bỏ cột xanh suốt trang, bảng dùng hết chiều ngang; xanh chỉ còn một khối sau tên giấy.
- Có trang tiếp nối: đầu trang gọn, lặp đầu bảng, số chứng từ và số trang; tổng tiền, ô ký ở trang cuối. Đã thử tổng gần 1,9 tỷ.
- Giấy đề nghị tách Tổng hồ sơ, Trừ đã tạm ứng, Đề nghị chuyển; thêm tên chủ tài khoản, mã số thuế nhà cung cấp, ký hiệu hoá đơn.
- Đơn đặt hàng thêm hạn thanh toán và ghi rõ đơn giá chưa gồm thuế.
- Bố cục chỉ dùng bảng và khối thường. Chưa chạy thử trên wkhtmltopdf; ngắt trang trong ảnh đặt tay theo số dòng. Hai việc này làm khi áp mẫu được chọn.

## Phải giữ khi áp mẫu được chọn vào app
- Thuế theo ngày cần hàng: từ 01/01/2027 máy tính 10%. Số 8% trong ảnh chỉ là số liệu giả.
- Giấy đề nghị hoàn ứng: đổi tên giấy, in người được hoàn ứng, số nhà cung cấp, tên bên bán ở từng dòng.
- Tên người lập và người duyệt đã lưu nằm dưới ô ký.
- Ghi chú riêng của từng khoản nằm trong ô nội dung, có nhãn.
- Chạy thật trên wkhtmltopdf với đơn 25 dòng, tên dài, tổng hàng tỷ.
