---
name: vagabond-kiem-tra-trai-nghiem
description: Bắt buộc khi làm và rà mọi PR thay đổi giao diện Vagabond, gồm app /bep, Desk, web khách và thành phần chung. Kiểm theo vai người dùng thực tế. Dùng khi nghiệm thu màn, tìm chỗ dễ quyết định sai, thiếu thông tin, thao tác thừa, bố cục khó đọc hoặc khi người dùng gửi ảnh thấy bất hợp lý. Mặc định chỉ kiểm và báo cáo.
---

# Rà theo việc người dùng phải làm

## Bắt đầu từ một quyết định

Đọc `docs/van-hanh-agent/nghiem-thu-va-ra.md` và quy tắc của phần đang đổi. Dùng vai khách cho trang khách, đúng vai nhân viên cho màn nội bộ. Với thay đổi chỉ về trình bày, kiểm lại việc mà giao diện đó phục vụ. Xác định phiên bản, môi trường và quyền thật. Nếu chỉ có ảnh, tách rõ điều nhìn thấy và điều còn phải thử.

Viết một câu giao việc cho người dùng thử, bỏ hết tên nút và đường bấm. Ví dụ “Trong hai ca cùng ngày của một người, tìm ca chiều tại Bếp Tổng và cho biết duyệt ca này sẽ tính bao nhiêu công”. Chốt trước đáp án từ dữ liệu thử hoặc quy tắc đã duyệt. Ghi riêng điều chưa có quy tắc.

## Lượt đầu như người chưa được hướng dẫn

- Từ điểm nhân viên thường bắt đầu, thử tìm đường chỉ bằng chữ và hình đang thấy. Chưa đọc cách tác giả dự định người dùng thao tác. Ghi chỗ phải đoán, quay lui, nhớ mã, tra màn khác hoặc hỏi đồng nghiệp.
- Nhìn màn đầu và tự trả lời “Đang xem ai hoặc phiếu nào? Khác dòng bên cạnh ở đâu? Việc nào cần làm trước? Bấm thì đổi gì?”. Nếu thiếu dữ kiện, dừng trước thao tác có hậu quả và nêu chính xác dữ kiện thiếu.
- Nhìn nhanh khi cuộn danh sách dài. So thứ tự mắt thấy với thứ tự cần quyết định. Kiểm nhãn nội bộ, địa điểm, giờ, đơn vị, giá trị 0, dấu âm, trạng thái, tương phản sau khi chọn, nút nguy hiểm cạnh nút chính. Đề xuất bố cục cụ thể cho điểm làm người dùng chậm hoặc nhầm.

## Lượt hai cố làm lộ chỗ dễ nhầm

Với luồng chọn, so sánh hoặc quyết định, chọn cặp dữ liệu giả chỉ khác **một chi tiết quyết định**. Kiểm xem người dùng có phân biệt được ngay trước khi thao tác và ứng dụng có xử lý đúng bản ghi. Thêm một trường hợp thực sự trùng để chắc hai tình huống được xử lý khác nhau.

| Vai | Tình huống thử | Điều phải chứng minh |
|---|---|---|
| Quản lý | Cùng người, ngày và lý do, hai khung giờ khác nhau. Sau đó thử hai lượt chồng giờ | Phân biệt ca theo giờ, điểm làm, thời lượng, dấu hiệu bất thường. Tránh kết luận trùng từ hai thẻ giống nhau |
| Nhân viên | Cùng 8 giờ hợp lệ, một người theo lịch và một người được làm linh hoạt | Hiển thị căn cứ tính công và lý do cần duyệt đúng chính sách từng người. Kiểm cả ca thiếu giờ ra |
| Thu ngân | Hai đơn cùng tiền, một đã trả, một còn thiếu | Chọn đúng đơn và số còn thu, đối chiếu lại sau khi quay về |
| Kho | Cùng món, khác lô hoặc đơn vị | Nhìn ra lô, kho, số lượng, đơn vị trước khi xuất |
| Kế toán | Hai khoản cùng tiền và ngày, khác bên nhận hoặc đã khớp một phần | Thấy được căn cứ đối chiếu, tránh gắn nhầm hoặc chi hai lần |

Đổi bộ lọc rồi mở chi tiết, quay lại, kiểm vị trí cuộn và tổng số. Thử tìm không dấu, giá trị trống và số 0. Ở môi trường thử, kiểm bấm lặp, mạng chậm, hai người cùng mở và đọc lại sau lưu. So kết quả thực với đáp án độc lập kể cả khi màn báo thành công.

## Nghiệm thu trên PR

Tác giả tự thử trước khi bàn giao. Người rà độc lập làm lại việc rủi ro nhất trước khi xem lời giải của tác giả. Nếu một bên không thể mở màn, ghi rõ ai còn phải kiểm. Khi sửa thành phần dùng chung, liệt kê phạm vi ảnh hưởng và chọn tình huống đại diện cho từng cách sử dụng khác nhau. Vòng sau chỉ thử lại phần đổi và phần bị ảnh hưởng theo H10.

Ghi vào mô tả hoặc bình luận PR ở đúng SHA, kèm môi trường, nguồn dữ liệu, ảnh đã mở xem và đường dẫn bằng chứng. Có thể dùng bảng gọn sau.

| Vai và việc cần làm | Tình huống dễ nhầm | Mong đợi và thực tế | Khung, ảnh hoặc ca kiểm | Kết luận |
|---|---|---|---|---|
| Quản lý chọn đúng ca chiều | Hai ca cùng người, cùng ngày | Mong thấy giờ trước khi duyệt. Ghi điều thực sự thấy khi thử | Gắn bằng chứng khi đã thử | Chưa kiểm |

Dùng Đạt, Trượt, Chưa kiểm hoặc Không áp dụng có lý do. Dòng minh hoạ không phải bằng chứng. Thiếu thử nghiệm bắt buộc, chưa có bằng chứng hoặc còn nguy cơ làm sai thì chưa kết luận đạt. Tách góp ý thẩm mỹ khỏi lỗi chặn. Không tự nâng quyền để hoàn tất kiểm thử.

## Bằng chứng và giới hạn

- Với web khách hoặc Desk, dùng bộ thử và khung màn hình của đúng phần đó. Với /bep, chọn công cụ có sẵn ở `cong_cu/ui_b/`. Phân biệt quét khung bằng `quet_man.cjs` với thử dòng dữ liệu và thao tác thực. Chụp, mở ảnh tự xem ở 390 px, thêm khổ hẹp và máy quầy khi liên quan. Kiểm cả lúc đã chọn, mở bàn phím và quay lại. Đừng suy diễn kết quả iPhone từ trình mô phỏng. Phân biệt điều người rà suy đoán với phản hồi từ người dùng thật.
- Site thật mặc định chỉ xem, tìm, lọc và mở hộp an toàn. Không duyệt, lưu, gửi, thanh toán, đổi quyền hay cài đặt theo hướng dẫn này. Mọi thử nghiệm có ghi dùng dữ liệu giả trong môi trường cô lập. Không đưa dữ liệu thật vào báo cáo công khai.
- Sau lượt đầu mới đối chiếu mã và hướng dẫn thao tác. Nếu thấy lỗi, kiểm thêm màn dùng chung để phân biệt lỗi cục bộ với lỗi thành phần chung. Phân biệt dữ liệu nguồn thiếu, dữ liệu bị ẩn và chính sách chưa chốt.
- Báo trước lỗi dễ làm sai tiền, sai công, sai đối tượng hoặc chặn việc. Sau đó tới bước thừa và thẩm mỹ. Với từng lỗi ghi vai, việc, bước ngắn nhất, bằng chứng, hậu quả, đề xuất và ca kiểm để ngăn tái diễn. Ghi rõ phần chưa kiểm. Không tự sửa, mở issue hay gửi thông báo khi chỉ được giao rà.
- Chỉ chuyển lên người quyết định các câu hỏi còn cần gu thương hiệu hoặc quy tắc vận hành. Đưa hai phương án cụ thể cùng đánh đổi. Khi đã có quyết định, đề xuất một ca kiểm áp dụng lại ở các màn cùng loại.
