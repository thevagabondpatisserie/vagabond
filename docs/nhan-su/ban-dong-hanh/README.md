# Bạn đồng hành: bản xem riêng

Bản thử trong `docs/`, chưa gắn vào app ERP.

- [Tám nhân vật](bang-xem.html): giữ bộ nhân vật hiện có.
- [Bảy hạt đậu](bang-hat-dau.html): lời cảm ơn riêng, không điểm hay xếp hạng.
- [Tịnh tâm nhỏ](bang-tinh-tam.html): chuỗi 18 hạt và cá mõ dùng chung `tinh-tam.js`.
- [Tịnh tâm toàn màn](thu-toan-man.html): vuốt lần hạt hoặc chạm gõ mõ.

## Tịnh tâm toàn màn hình

Bộ hình nét sáp màu, ba màu xanh cobalt `#0a35f5`, nâu đất `#6b3a1c`, trắng phấn, vẽ theo phong cách tranh
anh Việt gửi ngày 17/12 (tranh gốc không đưa vào repo). Bộ voxel trước nằm trong lịch sử git. Bảy ảnh WebP nền trong suốt nằm ở `toan-man/`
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

## Nền

Bốn nền cùng nét sáp màu do Codex vẽ, giữa để giấy trống cho chuỗi và cá, ở `nen/` (ảnh lớn 941 x 1647, 40 tới 125 KB, ảnh nhỏ `-nho` cho bảng chọn): Dòng suối
(mặc định), Thác nước, Trong chùa, Ao sen; thêm Nền trơn là màu cũ. Mã ở `nen-tinh-tam.js`, tách rời để app dùng lại:

```js
var nen = NEN_TINH_TAM.gan(man, { duong: '/thu/muc/nen/', hang: hangNutTrenCung });
nen.go(); // gỡ khi đóng hẳn màn
```

Nút Đổi nền mở bảng chọn, chạm là đổi ngay, máy nhớ ở `vgb_nen_tinh_tam`. Chỉ tải ảnh của nền đang chọn;
ảnh nhỏ tải khi mở bảng. Mất mạng thì giữ nền đang có và báo. Nền tĩnh, không hiệu ứng bay.
Nút, số đếm, lời nhắc có nền trắng riêng để đọc được trên mọi nền. `#hinh` phải có `position: relative` để nằm trên nền.

## Kiểm và xem

```sh
node kiem-hinh.cjs
node kiem-toan-man.cjs
node dong-goi-toan-man.cjs /duong/dan/ban-xem.html
```

Lệnh cuối gộp mã và hình thành một tệp xem không cần mạng. Đã mở bằng Chromium giả lập cảm ứng
390 x 670: kéo, vuốt, chạm nhanh, đổi kiểu, tắt tiếng đều đúng. Ảnh: `xem-toan-man.png`.
