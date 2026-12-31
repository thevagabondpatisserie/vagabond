# Bạn đồng hành: bản xem riêng

Bản thử trong `docs/`, chưa gắn vào app ERP.

- [Tám nhân vật](bang-xem.html): giữ bộ nhân vật hiện có.
- [Bảy hạt đậu](bang-hat-dau.html): lời cảm ơn riêng, không điểm hay xếp hạng.
- [Tịnh tâm nhỏ](bang-tinh-tam.html): chuỗi 18 hạt và cá mõ dùng chung `tinh-tam.js`.
- [Tịnh tâm toàn màn](thu-toan-man.html): vuốt lần hạt hoặc chạm gõ mõ.

## Tịnh tâm toàn màn hình

Hình do anh Việt chọn: cá chép gỗ đuôi quạt. Bảy ảnh WebP nền trong suốt nằm ở `toan-man/`
(cá mở mắt, cá nhắm mắt, chày, hai hạt gỗ, hạt cái mở mắt và nhắm mắt). Trang vẽ bằng canvas 2D,
không cần three.js. Mốc neo của từng ảnh ở bảng `HINH` trong `toan-man.js`.

Anh Việt chốt giữ cả ba kiểu lần chuỗi cho nhân viên tự đổi, máy nhớ kiểu đã chọn; đổi bằng nút ở đáy màn: Dây dọc, Vòng tròn, Vắt tay. Cỡ hạt và
quãng kéo tay ở bảng `KIEU`. Cứ 18 hạt gặp hạt cái. Vòng tròn là kiểu mở đầu: đưa ngón tay xoay
quanh chuỗi, đúng một vòng là 18 hạt; vuốt dọc ở giữa vòng cũng lần được. Hai kiểu kia vuốt dọc. Chuỗi theo tay hai chiều, kéo ngược không
trừ, thả thì hít về hạt gần nhất, trôi tối đa ba hạt; chạm là trượt một hạt trong 220 ms.

Gõ mõ: chạm bất cứ đâu, chày chạm đầu cá sau 60 ms, cá nhắm mắt cười. Cứ 5 tiếng mõ kèm
1 chuông, đánh cùng lúc với tiếng thứ năm.

Âm thanh tự tổng hợp (bảng `THANH`), không dùng bản thu. Cao độ và độ tắt dựng theo số đo một
bản thu tiếng mõ tụng kinh; anh Việt đã nghe và duyệt. Âm chỉ mở từ thao tác người dùng, có nút
tắt tiếng. Bộ đếm chỉ tồn tại trong lượt mở, không lưu số đếm. Chỉ nhớ kiểu chuỗi trên máy (`vgb_kieu_chuoi`).

Cá mõ 3D trong `tinh-tam.js`, `bang-tinh-tam.html` và ảnh `go-mo-*.png` là bản cũ, không dùng cho app.

## Kiểm và xem

```sh
node kiem-hinh.cjs
node kiem-toan-man.cjs
node dong-goi-toan-man.cjs /duong/dan/ban-xem.html
```

Lệnh cuối gộp mã và hình thành một tệp xem không cần mạng. Đã mở bằng Chromium giả lập cảm ứng
390 x 670: kéo, vuốt, chạm nhanh, đổi kiểu, tắt tiếng đều đúng. Ảnh: `xem-toan-man.png`.

## Tiếng gõ mõ (v1243)
Các bộ tiếng trong nút Đổi tiếng tạo bằng [tao_tieng_mo.py](tao_tieng_mo.py). Techno, Lofi, Handpan tự tổng hợp. Chạy lại xong chép vị trí in ra vào BO_TIENG của tinh_tam_toan_man.js.

Piano Satie là nhạc có sẵn, anh Việt chọn 30/12/2026: "Gymnopedie No 1" của Erik Satie, bản của Kevin MacLeod (incompetech.com), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), lấy ở Free Music Archive (mã 50943). Đã cắt một vòng 63 giây, chỉnh độ to, đổi sang đơn kênh. Giấy phép buộc ghi tên tác giả: dòng ghi công nằm trong bảng Đổi tiếng, không được bỏ.
