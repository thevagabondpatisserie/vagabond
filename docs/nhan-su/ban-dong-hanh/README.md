# Bạn đồng hành: bộ 8 nhân vật vẽ thử (bản nháp để anh Việt duyệt)

Anh Việt muốn màn Chấm công có nhân vật dễ thương cho nhân viên tự chọn, hơi hướng
Phật giáo, nhẹ nhàng (16/12/2026). Bản này CHỈ là hình vẽ thử để anh xem, chưa gắn
vào app, chưa có ô dữ liệu nào.

## Yêu cầu chung cho người vẽ (anh Việt đổi 16/12/2026 12:44: 3D khối pixel, xoay được)

Anh muốn nhân vật dạng 3D vẽ bằng three.js, xoay xem từ nhiều góc, nhưng nhìn PIXEL cho
dễ thương (kiểu khối vuông voxel, như đồ chơi xếp hình).

- Một trang duy nhất `bang-xem.html` trong thư mục này, mở thẳng trên điện thoại rộng
  390 px là xem được. three.js nạp từ CDN (một thẻ importmap tới bản ổn định mới nhất là
  đủ cho bản xem thử; khi đưa vào app sẽ chép tệp về repo).
- Mỗi nhân vật dựng bằng các khối lập phương bằng nhau (voxel), khoảng 12 đến 20 khối mỗi
  chiều, mô tả bằng dữ liệu trong `nhan-vat.js` (mảng lớp hoặc hàm dựng), không nạp mô hình
  ngoài, không lấy mô hình có bản quyền.
- Nhìn pixel: vẽ canvas ở độ phân giải thấp (khoảng 96 đến 128 điểm mỗi cạnh) rồi phóng to
  bằng CSS `image-rendering: pixelated`; ánh sáng mềm, màu phẳng, viền khối hơi tối hơn.
- Phong cách chung cho cả bộ: đầu to thân nhỏ (chibi), mắt hạt đậu, má hồng `#f9b7b0`,
  màu pastel. Bảng màu gợi ý: kem `#fff4e3`, bạc hà `#bdeedd`, xanh robin `#52d8f0`,
  sen hồng `#f7b6c8`, gỗ `#c8935f`, vàng bơ `#f6d27a`, nâu mực `#3b2f2a`.
- Xoay: mỗi nhân vật tự xoay chậm quanh trục đứng; kéo ngón tay để xoay tay (OrbitControls
  hoặc tự viết), thả ra thì xoay tiếp. Hơi nhún nhẹ như đang thở.
- Mỗi nhân vật có 3 dáng, chọn bằng 3 chip dưới hình (cao từ 44 điểm, chữ từ 13 điểm):
  - `Chào`: chắp tay cúi nhẹ (lúc Vào ca);
  - `Vươn vai`: giơ tay thư thả (lúc Ra ca);
  - `Ngủ`: nhắm mắt, đầu gật, vài khối chữ "z" nhỏ bay lên (ca đã xong).
- Trang xếp 8 thẻ, mỗi thẻ một nhân vật có tên tiếng Việt và một dòng giới thiệu. Để nhẹ
  máy, chỉ thẻ đang thấy trên màn mới vẽ (IntersectionObserver) hoặc dùng một renderer chung.
- Hiền lành, không chế giễu tôn giáo; chú tiểu và bé sen phải trang nghiêm, đáng yêu.
- Kèm một ảnh chụp PNG 390 px rộng của trang (`anh-xem-390.png`) và một ảnh GIF hoặc vài
  ảnh PNG cùng một nhân vật ở 4 góc xoay, để xem không cần mở trang.

## Thú cưng nuôi theo ngày đi làm (anh Việt 16/12/2026 12:44)

- Nhân vật là thú cưng của nhân viên, lớn dần theo số ca đã làm (như Finch), KHÔNG phạt:
  nghỉ phép, ốm, đi muộn không làm nó buồn hay mất cấp.
- Mỗi nhân vật có 3 cỡ lớn dần, chọn được bằng chip trên trang xem thử: `Mới gặp`,
  `Thân quen`, `Tri kỷ` (thêm chi tiết nhỏ như vòng hoa sen, khăn, hào quang nhẹ).
- Hình TO: trên trang xem thử mỗi nhân vật chiếm gần hết bề ngang 390 px (canvas vuông
  khoảng 340 px sau khi phóng), vì trên app nó sẽ đứng to ở đầu màn Chấm công.

## 8 nhân vật

| Mã | Tên hiện trên app | Gợi ý hình |
|---|---|---|
| `chu-tieu` | Chú tiểu | Chú tiểu đầu tròn trọc, áo nâu sồng, mắt cười hiền |
| `be-sen` | Bé Sen | Bông sen hồng có mặt, hai lá sen làm tay |
| `meo-muop` | Mèo mướp | Mèo mướp vằn nâu, đuôi cuộn, đeo khăn bạc hà |
| `banh-sung-bo` | Bánh Sừng Bò | Bánh croissant nướng vàng nâu, bảy đốt tròn mập chồng sâu, hai mút ngắn cong nhẹ, chân nhỏ |
| `rua-cham-rai` | Rùa Chậm Rãi | Rùa nhỏ mai bạc hà, vẻ thong thả |
| `chim-se` | Chim Sẻ | Chim sẻ tròn như cục bông, nâu nhạt |
| `than-den` | Thần Đèn | Thần khói xanh dương, đầu tròn đội khăn sen hồng, sao vàng trước trán, đuôi chữ S liền vòi đèn vàng đồng |
| `trang-ram` | Trăng Rằm | Mặt trăng tròn vàng nhạt có mặt, vài vì sao nhỏ |

Có nhân vật không mang nghĩa tôn giáo (mèo, bánh, rùa, chim, thần đèn, trăng) để bạn
nào không theo đạo cũng có lựa chọn.


## Ghi chú hình hiện tại

- Bánh Sừng Bò có bảy múi tròn, rãnh lõm, hai mút ngắn và chân nhỏ.
- Nơ bạc hà rộng 5, cao 3 khối: hai cánh tam giác, nút giữa xanh `#80ba95`.
- Chào ẩn nơ, chắp tay trước ngực; Vươn vai nâng mút bánh; Ngủ nghiêng nhẹ.
- Thần Đèn có đầu tròn thu dần ở trán và cằm, khăn sen hồng ôm đỉnh.
- Cánh tay `#3fa9dc`, bàn tay đầu mút `#8fdcf5`; cổ Chào có ngấn `#58c4ec`.
- Vươn vai có khe trống giữa tay và má từ ngang mắt; Ngủ buông tay.
- Đuôi khói chữ S nối vòi đèn vàng, quai rỗng, vòi cong, nắp và núm nhỏ.
- Tri kỷ có ba chấm sáng mỗi mặt đèn; sao bay tăng theo cấp, chữ ngủ tím nhạt.
