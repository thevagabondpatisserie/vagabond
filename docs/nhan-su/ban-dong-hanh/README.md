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
| `gau-truc` | Gấu Trúc | Gấu trúc con ngồi xếp bằng, tay chắp, bụng kem và nhánh tre bạc hà |
| `than-den` | Thần Đèn | Thần khói xanh dương, đầu tròn đội khăn sen hồng, sao vàng trước trán, đuôi chữ S liền vòi đèn vàng đồng |
| `canh-cut-dau-bep` | Cánh Cụt Đầu Bếp | Cánh cụt xanh than, mặt trái tim, mũ đầu bếp ba múi, tạp dề xanh robin và phới lồng |

Có nhân vật không mang nghĩa tôn giáo (mèo, bánh, rùa, gấu trúc, thần đèn, cánh cụt) để bạn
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

- Gấu Trúc: "Chậm một chút, thở một chút." Đầu kem, tai và tay đen mềm.
  Quầng mắt `#4a4246` là lớp đặc liền mặt có mặt trước chung để không lộ sọc kem khi xoay.
  Mắt `#2b2422`, đốm sáng trắng 2 x 2 nét nhỏ. Ngủ chỉ có mi kem `#fff7ec`
  cong xuống, dày hai nét nhỏ, không con ngươi hoặc đốm sáng.
  Chào giữ dáng chắp tay, đệm hồng và tre chéo sau vai. Vươn vai nắm hai đầu tre
  ngay trên tai, năm lá, thân `#80ba95` liền mạch. Ngủ ôm tre.
  Cấp 2 có lá trên tai, cấp 3 có hoa sen nhỏ và thân tre dày hơn.
- Cánh Cụt Đầu Bếp: "Lò ấm rồi, mình cùng làm bánh nhé." Đầu cầu xanh than
  `#4b5c7a` rộng và sâu 11 khối, thân tròn bầu rộng bằng đầu. Mặt trái tim kem
  chỉ ở giữa và dưới mặt trước, viền hai bên ít nhất hai cột; rãnh giữa nối trán.
  Trán còn ít nhất hai hàng xanh than dưới mũ ở mọi dáng và cấp.
  Mũ trắng `#fffdf8` nằm trên đầu, đế rộng 7 cao 2, chân đế `#ddd3c8`, chỏm ba múi
  rộng 10 cao 4 với rãnh `#e6ddd2`; mũ chiếm khoảng 30% chiều cao.
  Cánh mái chèo dày 2 tới 3 khối, đầu tròn. Chào cầm phới lệch phải,
  lộ croissant 5 x 3 giữa tạp dề xanh robin; Vươn vai giơ phới; Ngủ buông phới.
  Cấp 2 có nút kem, cấp 3 có croissant nhỏ trên mũ. Nơ sau lưng, không khăn quàng.


## Đậu tích phước

Mở [bang-hat-dau.html](bang-hat-dau.html): “Một hạt đậu nhỏ, một lời cảm ơn riêng.
Không điểm, không xếp hạng.” Bảy hạt đi kèm lời cảm ơn cuối ca gửi riêng cho đồng
nghiệp, không có chip dáng hoặc cấp.

| Mã | Tên | Hình và món quà |
|---|---|---|
| `dau-cam-on` | Đậu Cảm Ơn | Xanh `#a9d98c`, ôm trái tim hồng `#f58fa8`, chỉ một lời cảm ơn |
| `dau-tra-sua` | Tặng kèm trà sữa | Đỏ dịu `#e58a7b`, ly nắp vòm, trân châu và ống hút hồng |
| `dau-ca-phe` | Tặng kèm cà phê | Nâu sữa `#c99a6b`, tách kem có khói và đĩa lót |
| `dau-bua-trua` | Tặng kèm bữa trưa mai | Vàng `#f2cb5e`, bento mở nắp, cơm, trứng, rau và đũa |
| `dau-banh-trang-tron` | Tặng kèm bánh tráng trộn | Cam mơ `#f3ad78`, túi nilon miệng loe, sợi bánh tráng, xoài, rau răm, trứng cút, ớt và hai que tre chéo |
| `dau-do-tay` | Tặng kèm một lần đỡ ca bận | Xanh robin `#7fdcec`, giơ hai tay, băng đô bạc hà |
| `dau-mon-khac` | Tặng kèm món khác | Tím nhạt `#c3aae8`, hộp quà kem, nơ và ruy băng hồng `#f58fa8`, trái tim nhỏ trên nắp |

`hat-dau.js` chứa dữ liệu và hàm dựng riêng, nạp trước `nhan-vat.js`. Trang mới đặt
`window.BAN_DONG_HANH_BO = "hat-dau"` trước khi nạp script. Cả hai bộ dùng chung
renderer, nhún, tự xoay, kéo tay, phím mũi tên, chế độ giảm chuyển động và camera.
`bang-xem.html` vẫn chỉ hiện tám bạn cũ.

Ví dụ khóa góc: `bang-hat-dau.html#nv=dau-tra-sua&goc=25`. Canvas giữ các dataset
`goc`, `dang=chao`, `cap=2`; `document.documentElement.dataset.sanSang` báo hình đã
vẽ. Đậu không đổi dáng/cấp theo hash.

- `node kiem-hinh.cjs`: 2.520 góc đậu, mắt liền mặt, tay liền thân, bắt 21/21
  đột biến mắt/tay; đối chiếu SHA-256 của năm hạt giữ lại và tám bạn cũ ở đủ 72 biến thể.
  Hai hạt mới giữ nguyên hình học thân, mặt, tay, mầm; kiểm túi loe và sợi ló lên,
  bắt 3/3 đột biến món quà.
- Ảnh chiếu nhiều góc: chạy `node chieu-hat-dau.cjs <tệp.jpg>` (0, 25, 90, 180, 270 độ và cỡ 64 px).
  Đây là ảnh chiếu trực tiếp từ voxel, không phải ảnh chụp WebGL.
  Dựng lại bằng `node chieu-hat-dau.cjs` khi môi trường đã có `@napi-rs/canvas`.
- Trang giữ bố cục co theo chiều rộng và chữ từ 13 px. Lần sửa bộ bảy hạt đã
  xem ảnh chiếu năm góc và cỡ 64 px; chưa kiểm WebGL, hash/dataset, thao tác
  xoay và bố cục 390 px trong trình duyệt.

Các PNG trong `hat-dau/` và `bang-hat-dau.png` là bản sáu hạt trước lần sửa này,
được giữ nguyên theo yêu cầu; chưa đồng bộ với bộ bảy hạt trong mã.
Bản xem hiện tại dùng HTML và JPEG chiếu màu ở trên.

## Tịnh tâm

Mở [bang-tinh-tam.html](bang-tinh-tam.html): "Một phút lặng cho mình. Không tính
điểm, không cần đủ số." Hai hình `lan-chuoi` và `go-mo` dựng trong `tinh-tam.js`,
dùng renderer chung qua `window.BAN_DONG_HANH_BO = "tinh-tam"`. Không thay khối
của tám nhân vật và bảy hạt đậu cũ.

- Lần một hạt: bốn khung trong 500 ms, 18 hạt chuyển một nấc, hạt cái và tua đứng
  yên. Chẵn lẻ nấc giữ màu nối liền qua hai nấc. Gõ một tiếng: nghỉ, gõ, nghỉ trong
  400 ms; Web Audio chỉ phát sau khi bấm và có nút tắt tiếng.
- Lượt bấm được xếp hàng, bộ đếm chỉ trong trang, không lưu. Giảm chuyển động đổi
  ngay sang dáng hoạt động rồi về nghỉ, không tự xoay hay nhún. Bình thường tự xoay
  qua lại trong khoảng -25 tới 25 độ; kéo và phím mũi tên vẫn xoay tự do.
- Ví dụ: `bang-tinh-tam.html#nv=lan-chuoi&dang=lan&buoc=2&goc=25` hoặc
  `#nv=go-mo&dang=go&goc=335`. Hash chọn trạng thái lúc tải trang; có `goc` thì dừng
  tự xoay. `nac=1` chọn nấc lẻ. Canvas có dataset `nv`, `dang`, `buoc`, `nac`, `goc`, `cap`.
- `node kiem-hinh.cjs` kiểm thêm 6.480 góc, mắt liền mặt, đúng 18 hạt, điểm chạm
  chày, nối bước 4 với bước 0 nấc kế, chu kỳ màu hai nấc, lượt bấm liên tục và
  giảm chuyển động; bắt 5/5 đột biến mặt, hạt và tiếp xúc cùng 9/9 đột biến nhận diện hình.
  Dấu vân tay kiểm đủ 15 hình cũ.
- `node chieu-tinh-tam.cjs [duong-dan.html]` xuất bản chiếu màu SVG tự chứa,
  bốn góc 0, 25, 90, 335 độ và cỡ 64 px cho từng dáng, không cần cài thư viện.
  Đây là bản chiếu voxel, không phải ảnh WebGL.
- Đã mở `bang-tinh-tam.html` bằng Chromium ở 390 px: không cuộn ngang, nút cao 48 và 52 điểm,
  bấm nhanh bảy lượt đếm đủ. Chưa nghe tiếng mõ và chưa thử trên iPhone thật.

Ảnh nền trong suốt 128 px để đưa vào app, thư mục `tinh-tam/`; ảnh xem cả bộ: `bang-tinh-tam.png`.

- `go-mo-nghi.png`, `go-mo-go.png`: một tiếng là nghỉ, gõ khoảng 0,15 giây, nghỉ.
- Một hạt lẻ: `lan-chuoi-nghi`, `lan-chuoi-lan-0` tới `lan-3`, rồi `lan-chuoi-nghi-le`.
- Một hạt chẵn: `lan-chuoi-nghi-le`, `lan-chuoi-lan-4` tới `lan-7`, rồi về `lan-chuoi-nghi`.
  Hai màu hạt xen kẽ nên phải luân phiên hai chuỗi khung này thì hình mới không giật.
