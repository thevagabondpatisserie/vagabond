# Hướng dẫn máy dạng SOP có hình (31/12/2026)

## Anh Việt chốt
- "Khi mà Kiên nhận trên app thì sẽ đọc hướng dẫn sử dụng, vệ sinh, quy trình máy." (18:40)
- Xem bản đầu (ba chip chữ Cách dùng, Vệ sinh, Quy trình): "Không có tính thiết kế gì cả và cũng không khoa học", ba phần đó
  "là anh nghĩ và nói đại thôi, chứ em đi tra mấy phần mềm lớn xem họ làm cái SOP cho phần này như thế nào", "vẽ luôn được cả
  hình ảnh minh họa thì càng tốt. Máy tự vẽ hoặc là có hình chụp thật", "có những cái bộ phận đặc thù vệ sinh rất khó, nên
  phải chụp hình" (18:55).
- Ba ảnh anh gửi: khung SOP (mục đích, ai làm, khi nào làm, cần có, các bước có hình, kiểm đạt, khi gặp lỗi, ngày cập nhật),
  dải bước 1 tới 4 mỗi bước một hình nét, và chín mục của một SOP (Whatfix).

## Phần mềm lớn làm thế nào
| Nguồn | Rút ra |
|---|---|
| [iFixit / Dozuki](https://about.ifixit.com/Wiki/Work_Instruction_Creation_Tips) | Mỗi bước một tên rõ và một ảnh; bước khó có ảnh toàn cảnh và ảnh gần; dấu trên ảnh khớp với dòng chữ |
| [Dozuki](https://www.dozuki.com/blog/feature-spotlight-photo-markup-and-special-bullets) | Màu dấu trên ảnh trùng màu dòng chữ; Cẩn thận, Lưu ý là ký hiệu riêng, dùng ít |
| [SwipeGuide](https://medium.com/@Swipeguide/how-to-write-a-good-instruction-manual-creating-digital-work-instructions-81892904793d) | Máy, chủ đề, bài, bước; mỗi bài tối đa 10 tới 12 bước, cần nhớ thì 5 tới 7; câu bắt đầu bằng động từ; tách riêng cảnh báo và cách xử lý lỗi |
| [MaintainX](https://getmaintainx.com/blog/tips-for-writing-maintenance-standard-operating-procedures) | Có ngày cập nhật, an toàn, người đọc xác nhận đã đọc và hiểu |

## Thiết kế đề nghị
1. **Chia theo việc, không chia theo loại chữ.** Cân: Đếm hàng, Lau cân cuối ca, Kiểm cân đầu ca, Cân báo sai thì làm gì.
   Mỗi việc một thẻ: hình, tên, khi nào làm, mấy bước, cần có gì.
2. **Từng bước, vuốt ngang là mặc định** (anh Việt chọn 19:19: "Làm theo mẫu 3 ấy. Xem kiểu ngang"). Mỗi lần một hình to có
   dấu số, tên bước là động từ, một hai câu, tối đa một ô Cẩn thận; tấm kế ló ở mép phải. Bấm Xem cả bài thì cuộn dọc một
   mạch, cho người đang bận tay. Máy nhớ cách xem vừa chọn.
3. **Cuối bài là Đạt khi và Nếu gặp.** Đạt khi: dấu hiệu nhìn thấy được. Nếu gặp: lỗi và cách xử, có nút Báo hỏng.
4. **Hình.** Ảnh Kho chụp thật tại máy luôn thắng; chưa có ảnh thì dùng hình nét máy vẽ sẵn (SVG trong app, không tải thêm).
   Bộ phận khó vệ sinh: thêm bước riêng, chụp ảnh gần, chạm lên ảnh để đặt dấu số,
   thêm ảnh lúc bẩn để so. Khung hình luôn 4:3 nên dấu số rơi đúng chỗ ở mọi cỡ màn.
5. **Dùng lại theo model.** Máy cùng hãng, model và loại dùng chung một bản đã sửa, khỏi soạn lại. Bản nằm ở bảng riêng Vagabond Huong Dan May, nên máy đổi model hay ngưng dùng thì bản của model cũ vẫn còn.
6. **Màn Nhận tài sản.** Bước 2 là danh sách việc có hình, bấm vào đọc, đọc xong hiện Đã xem. Chỉ nhắc, không chặn bấm nhận.

Lưu kèm bản đang xem: có người sửa chen giữa thì báo, không ghi đè. Chữ dài quá thì báo đúng chỗ, không tự cắt.

Dữ liệu: một ô JSON trên `Vagabond Thiet Bi`, mọi đường ghi đi qua `bao_tri.luu_huong_dan`; ảnh theo đường tải ảnh của bảo trì.
Không doctype mới, không phân hệ mới: hai màn con của chi tiết máy (xem bài, sửa bài).

## Đã góp ý và chốt
- Rà thiết kế trên PR 1380: chia theo việc, có kiểu cuộn dọc, cặp ảnh bẩn và sạch, khoá theo model, không cắt chữ, tách Đã xem
  khỏi câu cam kết, không ghi cứng sức cân vì cùng dòng ALC có nhiều cỡ.
- Hình cân là hình minh hoạ máy vẽ, bài Kiểm cân đầu ca và Lau cân cuối ca do máy soạn: cân về phải đối chiếu sách của hãng.

## Bài cho tủ đông, tủ mát
Anh Việt 19:19: "Soạn hết cho mấy cái tủ đông tủ mát được không? Phải vệ sinh lưới lọc các thứ,... hoshizaki có cách vệ sinh."
Bốn bài theo nhịp làm: mỗi ngày, mỗi tuần, hai lần một tháng, mỗi tháng. Bài mỗi tháng là các bước của phiếu Đã vệ sinh.

| Việc | Nguồn Hoshizaki |
|---|---|
| Lưới lọc: xem ít nhất hai lần một tháng, rửa khi bẩn hoặc hiện cH; không chạy thiếu lưới; nước không quá 40 độ | [Hoshizaki Úc, bảo trì](https://hoshizaki.com.au/announcements/hoshizaki-maintenance/), [sách RT-186MA-A](https://hoshizaki.com.au/wp-content/uploads/2023/03/RT-186MA-A-Instruction-Manual.pdf) |
| Dàn nóng: mỗi tháng, cọ mềm hoặc máy hút bụi, không dùng nước | Sách PRO UPRIGHT HRV, HFV của Hoshizaki Đông Nam Á |
| Trong, ngoài tủ mỗi tuần; gioăng, kệ, khay nước xả; không dùng cồn, chất tẩy mạnh | [Tờ vệ sinh HR, HF của Hoshizaki Nhật](https://www.hoshizaki.co.jp/topics/mente/mente_hr.pdf) |

Tiệm tự ghi thêm, không có trong sách hãng: mức nhiệt độ 2 tới 4 độ và -18 độ, mốc chờ 30 phút, kẹp giấy thử gioăng. Lòng tủ
hãng khuyên lau mỗi tuần; bài mỗi tuần mới lau gioăng và thân ngoài, lòng tủ nằm ở bài mỗi tháng vì phải dỡ hết hàng, Kho thấy bẩn thì lau sớm hơn.

## Bài cho lò nướng, máy trộn bột, máy cán bột
Anh Việt 19:28: "Lò nướng các thứ nữa, em có chất tẩy rửa lò, lò sàn, lò đối lưu. Máy trộn bột công suất lớn, bàn máy cán bột ngàn lớp."
Mỗi loại ba bài: cách dùng, làm cuối ca, vệ sinh lớn mỗi tháng. Chưa tìm được sách đúng model máy của tiệm, nên dựng từ sách máy cùng loại; máy nào có sách kèm thì Kho đối chiếu rồi sửa trên app.

| Việc | Nguồn |
|---|---|
| Lò đối lưu: lau mỗi ngày khi đã nguội, khăn mềm hơi ẩm; không tia nước, không bột chà | [Unox XVC](https://www.manualslib.com/manual/902532/Unox-Xvc.html?page=72) |
| Lò đối lưu: nước ấm và chất tẩy nhẹ, không clo, không xút, không cọ sắt; xem mỡ bám cánh quạt | [Sách lò đối lưu AIB0072](https://cdn.abicart.com/shop/ws67/38067/art53/207868953-438bcc-CierreAIB0072-GB-manual_202501.pdf) |
| Lò sàn đá: quét trong ngày; khăn hơi ẩm quấn đầu chổi; đợi nguội hẳn mới lau | [PizzaMaster](https://manualedistruzioni.it/pizzamaster/kitchen-appliance/pm-732ed/user-manual/1cekb) |
| Lò sàn: kính nguội hẳn mới lau; hút góc, cạo vết bám mỗi tháng | [Empire Bakery Equipment](https://empirebake.com/blog/2025/05/28/deck-oven-maintenance-keep-your-oven-in-top-baking-condition) |
| Máy trộn xoắn: nước trước, bột sau, số chậm trước; chụp che phải hạ; lau cuối ngày, tránh đọng nước trong cối | [Estella SM40, SM60](https://www.webstaurantstore.com/documents/pdf/348sm40-60_manualv2.pdf) |
| Máy trộn: rút điện, không xịt nước, không javel, không cọ sắt; dừng rồi mới đổi số | [Globe SP20](https://cdn.shopify.com/s/files/1/0091/3152/4151/files/Globe_SP20_Product_Manual.pdf) |
| Máy cán: chất tẩy pH 6 tới 8; chải khô mỗi ngày; băng vải giặt mỗi tháng dưới 40 độ; dao gạt bén; không thổi hơi, không xịt nước | [Rondo Econom](https://www.webstaurantstore.com/documents/pdf/econom_4000_stm_sso_be505402_ba_en.pdf) |

Tiệm tự ghi thêm, không có trong các sách trên: mốc 40 độ mới lau lò, đá lò nứt khi gặp nước, đem bột vào tủ mát khi bơ chảy.

## An toàn và bài chưa đối chiếu
- Mùi khét, khói, tia lửa đứng riêng, không gộp với lỗi quá tải: dừng ngay, ngắt điện nếu tới được an toàn, báo hỏng, không chạy lại khi thợ chưa kiểm.
- Thời gian đắp chất tẩy theo nhãn can; nhiệt độ, thời gian chạy không và cách thử chụp che theo sách kèm máy. Không ghi cứng con số chưa có nguồn.
- Bài máy soạn mang dấu Chưa đối chiếu với máy thật, hiện ở danh sách bài và trong từng bài, mở bằng tem QR hay lúc Nhận tài sản đều thấy. Kho tích Đã đối chiếu ở màn Sửa hướng dẫn thì dấu mất.

## Chất tẩy rửa
Anh Việt 19:29: "Ghi nước tẩy rửa trung tính nhé. em tra toàn bộ mã hàng chất tẩy rửa mà mình mua vào ấy để sử dụng tên sản phẩm, mã sản phẩm cho đúng trong tài liệu."
Mã lấy từ bảng rà mã ngày 23/12/2026, chưa đọc lại trên site.

| Mã | Tên trên app | Dùng trong bài |
|---|---|---|
| CCDC00257 | Nước rửa chén (Hygi) | Chất tẩy của mọi bài, ghi là Nước tẩy rửa trung tính. [Hygi ghi loại không mùi](https://hygi.vn/san-pham/nuoc-rua-chen-bat-dung-cu-nha-bep-hygi-neutral-detergent-khong-mui-khong-mau-ph-trung-tinh/) có pH 6 tới 8, vết nhẹ pha 1:50, vết vừa 1:10. Kho đối chiếu nhãn can |
| CCDC00063 | Nước tẩy trắng (javel) | Cấm |
| CCDC00057 | Nước tẩy bồn cầu | Cấm |
| CCDC00066 | Cồn thực phẩm 70 độ | Không dùng lên nhựa, gioăng, băng tải |
| CCDC00068 | Nước giặt tẩy dầu mỡ | Đồ giặt, không dùng cho máy |
| CCDC00256 | Nước lau sàn | Không dùng cho máy |

Chưa có mã nước tẩy chuyên cho lò. Mua loại nào thì hỏi hãng lò trước, rồi thêm vào bài Vệ sinh lớn.
