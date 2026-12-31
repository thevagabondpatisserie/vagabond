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
5. **Dùng lại theo model.** Máy cùng hãng và model dùng chung bài đã sửa gần nhất, khỏi soạn lại.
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
