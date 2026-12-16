# Bạn đồng hành: bản xem riêng

Bản thử trong `docs/`, chưa gắn vào app ERP.

- [Tám nhân vật](bang-xem.html): giữ bộ nhân vật hiện có.
- [Bảy hạt đậu](bang-hat-dau.html): lời cảm ơn riêng, không điểm hay xếp hạng.
- [Tịnh tâm nhỏ](bang-tinh-tam.html): chuỗi 18 hạt và cá mõ dùng chung `tinh-tam.js`.
- [Tịnh tâm toàn màn](thu-toan-man.html): vuốt lần hạt hoặc chạm gõ mõ.

## Cá mõ và toàn màn

Cá mõ dựng trên lưới 0,5: đầu cầu, thân thuôn, đuôi hai thuỳ, màu gỗ ấm,
mắt và má bám mặt cầu. Khe cười khoét vào lớp gỗ, giữ lõi tối bên trong.
Đệm đỏ rượu tròn có viền vàng. Chày xoay quanh đuôi cán khi gõ.
Góc nghỉ quay mũi về người xem 15 độ, nhìn xuống 12 độ; toàn màn căn thân rộng 86%.
Vòng âm thanh xuất phát từ vùng đỉnh đầu, vẽ phía sau cá.

Chạm lần hạt được xếp hàng, mỗi nấc trượt 220 ms. Vuốt trực tiếp huỷ hàng đợi
để theo tay; thả hít về hạt gần nhất, trôi tối đa ba khoảng hạt.
Dây vàng nằm phía sau các hạt; ánh sáng trên hạt lớn cố định theo màn hình.
Bộ đếm và gợi ý có nền kem mờ 85%, chữ 15 px, nổi trên canvas.

Âm thanh tự tổng hợp trong `toan-man.js` (bảng `THANH`), không dùng bản thu. Cao độ và
độ tắt dựng theo số đo một bản thu tiếng mõ tụng kinh: mõ trầm gọn quanh 640 Hz có
vang phòng, chuông 318, 889, 1.644 Hz ngân khoảng 9 giây. Cứ 5 tiếng mõ kèm 1 chuông,
đánh cùng lúc với tiếng thứ năm. Âm chỉ mở từ thao tác người dùng; có nút tắt tiếng.
Bộ đếm chỉ tồn tại trong lượt mở, không lưu dữ liệu.

## Kiểm và xem

Chạy từ thư mục này, dùng Node có sẵn:

```sh
node kiem-hinh.cjs
node kiem-toan-man.cjs
node dong-goi-toan-man.cjs /duong/dan/three.min.js /duong/dan/ban-xem.html
```

Hai bộ kiểm bao gồm dấu vân tay tám nhân vật và bảy hạt đậu, hình học,
6.480 góc Tịnh tâm, 1.260 tia qua vùng lõi khe, tiếp xúc chày,
5 chạm nhanh ra đủ 5 hạt và 5 tiếng, biên độ âm và đóng gói.
Kiểm tia là lấy mẫu hình học, không thay kiểm ảnh WebGL mọi góc.

Đã mở bản đóng gói bằng Chromium có WebGL, giả lập cảm ứng 390 x 844: kéo, vuốt,
chạm nhanh, tắt tiếng đều đúng, khoảng 60 khung hình một giây, không lỗi. Ảnh:
`xem-toan-man.png`. Chưa nghe tiếng và chưa thử trên Safari của iPhone thật.

Trang thường tải three.js 0.160.1 từ CDN. Lệnh đóng gói nhúng thư viện và hai
script để xem không cần mạng; từ chối ghi đè tệp đích. Ảnh 128 px nền
trong suốt để dùng làm biểu tượng nhỏ nằm ở `tinh-tam/`, ảnh cả bộ là `bang-tinh-tam.png`.
