# Kế hoạch tự động hoá Nhân sự: Phòng Nhân sự (Adecco) chỉ nhận dữ liệu tính lương

Bản 11/12/2026, chờ Codex rà và anh Việt chốt. Chưa code.

## 1. Tóm tắt cho anh Việt

- **Vấn đề:** Phòng Nhân sự bên ngoài (Adecco) báo phạm vi hợp đồng của họ chỉ là lấy thông tin nhân sự và dữ liệu chấm công để tính lương. Các thao tác trên hệ thống (sửa công, sửa ca, tạo hồ sơ nhân viên...) là việc của Vagabond; muốn họ làm tiếp thì trả thêm phí quản lý hằng tháng.
- **Hướng đề xuất:** chọn hướng "Vagabond tự làm", nhưng người làm là MÁY cộng các bước duyệt đã có trong app, không thuê thêm người quản trị nhân sự. Phòng Nhân sự chỉ còn nhận một bộ dữ liệu tính lương mỗi tháng (máy tự gửi) và một tài khoản chỉ xem.
- **Kết quả sẽ thấy:** Phòng Nhân sự không phải bấm gì trên app. Quản lý bộ phận xử lý công, ca của người mình trong Cấp quản lý duyệt đơn và Việc cần làm. Kế toán hoặc giám đốc duyệt hồ sơ người mới, nghỉ việc, đổi lương. Mỗi tháng máy khoá kỳ công và gửi bộ dữ liệu tính lương.
- **Anh cần quyết:** 6 điểm ở mục 6.

## 2. Hiện trạng trên app (đọc mã ở main 0ddad6b, v785)

Phần lớn phân hệ Nhân sự đã có: chấm công (wifi, định vị, ảnh, thiết bị), lịch và mẫu lịch, sáu loại yêu cầu và Cấp quản lý duyệt đơn, bảng chấm công ngày và tháng, sửa giờ có lý do, khoá kỳ, xuất Excel bảng công, nhắc quên chấm qua Zalo, phép năm còn lại, Công việc của ca, onboard, hồ sơ người mới tự hoàn thiện, đánh giá thử việc, mời nhân viên, chuyển hồ sơ từ iPOS HRM, báo cáo nhân sự tổng quan.

Ba chỗ mã hiện đang **buộc** tài khoản Phòng Nhân sự phải bấm (khi đã có tài khoản Phòng Nhân sự thì Kế toán, giám đốc không bấm thay được):

| Bước | Mã | Hiện |
|---|---|---|
| Duyệt onboard (mốc kích hoạt, ứng viên thành Đã nhận việc, mời người mới) | `onboard.kiem_viec` viec `pns_duyet` | Chỉ vai Phòng Nhân sự |
| Duyệt hồ sơ người mới (tạo hồ sơ Nhân viên) | `ho_so_nhan_su.nguoi_duyet_duoc` | Chỉ vai Phòng Nhân sự |
| Ghi nhận đã ký hợp đồng sau thử việc | `thu_viec.kiem_viec` viec `pns_xong` | Chỉ vai Phòng Nhân sự |

Chưa có trên app:
- Báo nghỉ việc chung (hiện chỉ có đường thử việc Không đạt ghi ngày làm cuối).
- Đổi lương, chức vụ, loại nhân viên có duyệt (lương hiện chỉ đi qua phiếu onboard).
- Gửi tự động dữ liệu tính lương tháng; danh sách biến động nhân sự trong tháng.
- Giao việc cho quản lý bộ phận khi bảng công còn dòng cần sửa trước hạn khoá kỳ.

## 3. Từng đầu việc: ai làm sau khi đổi

| Đầu việc Phòng Nhân sự đang làm hoặc bị nhờ | Sau khi đổi | Máy làm | Người duyệt |
|---|---|---|---|
| Tạo hồ sơ nhân viên mới | Người mới tự điền trên app (đã có) | Kiểm đủ ô bắt buộc, đủ hai mặt căn cước, ngày sinh hợp lệ, số căn cước không trùng; tạo hồ sơ Nhân viên khi duyệt | Kế toán hoặc giám đốc (thay Phòng Nhân sự) |
| Duyệt onboard | Bỏ bước Phòng Nhân sự duyệt: Kế toán hoặc giám đốc duyệt là mốc kích hoạt | Gửi email báo Phòng Nhân sự người mới, lương, ngày bắt đầu (chỉ để họ biết, không chờ trả lời) | Kế toán hoặc giám đốc (đã có) |
| Ký hợp đồng sau thử việc | Kế toán hoặc giám đốc bấm Đã ký hợp đồng | Đưa người lên chính thức vào danh sách biến động tháng | Kế toán hoặc giám đốc |
| Điều chỉnh công, ca (quên chấm, sửa giờ, ca phát sinh, bổ sung công) | Nhân viên gửi Bổ sung công; quản lý bộ phận duyệt hoặc sửa giờ (đã có) | Mỗi sáng quét bảng công hôm trước, dòng cần sửa giao vào Việc cần làm của đúng quản lý bộ phận, nhắc Zalo nhóm bộ phận; hạn trước ngày khoá kỳ | Quản lý bộ phận |
| Xếp ca | Quản lý bộ phận (đã có, mẫu lịch) | | |
| Khoá kỳ công | Máy khoá ngày khoá kỳ trong Cài đặt nếu sạch | Còn dòng cần sửa thì không khoá, báo Kế toán danh sách còn lại | Kế toán khi còn dòng |
| Xuất bảng công, thông tin nhân sự | Máy tự gửi bộ dữ liệu tính lương sau khi khoá kỳ (mục 4) | | |
| Nghỉ việc | Quản lý bấm Báo nghỉ việc (ngày làm cuối, lý do) | Ngày làm cuối: bỏ ca sau ngày đó, tắt tài khoản app hôm sau, hồ sơ Nhân viên Left, vào danh sách biến động, đếm hạn xoá giấy tờ 30 ngày (đã có) | Kế toán hoặc giám đốc |
| Đổi lương, chức vụ, loại nhân viên, bộ phận | Quản lý đề xuất, ghi ngày hiệu lực | Vào danh sách biến động tháng | Kế toán hoặc giám đốc |
| Chuyển hồ sơ iPOS, mời tạo tài khoản | Giám đốc (đã được) hoặc người nội bộ giữ vai Phòng Nhân sự | | |

## 4. Bộ dữ liệu tính lương mỗi tháng

Máy gửi email tới địa chỉ Phòng Nhân sự trong Cài đặt nhân sự, ngay sau khi kỳ công khoá. Một tệp Excel, ba tờ:

1. **Bảng công**: như tệp Xuất Excel hiện có (mã, họ tên, bộ phận, số ca, công, giờ công, đi muộn, về sớm, quên chấm, nghỉ, ca phát sinh).
2. **Nghỉ theo loại**: số ngày mỗi loại nghỉ đã duyệt của từng người (phép năm, lễ Tết, việc riêng có lương, ốm, không lương), vì tính lương cần tách có lương và không lương.
3. **Biến động trong tháng**: người mới (ngày bắt đầu, loại nhân viên, lương thử việc và chính thức từ phiếu onboard), lên chính thức, nghỉ việc (ngày làm cuối), đổi lương, chức vụ, bộ phận (ngày hiệu lực).

Luật:
- Tệp có lương chỉ đi tới email Phòng Nhân sự trong Cài đặt, không có nút xuất cho quản lý; giữ luật 10.3 cho các nút Xuất Excel khác (không lương, không ảnh, không vị trí, không số giấy tờ).
- Chỉ gửi khi kỳ đã khoá. Mở lại kỳ rồi khoá lại thì gửi bản mới, tiêu đề ghi "Bản thay thế lần N".
- Gửi xong ghi nhật ký (giờ gửi, người nhận, mã băm tệp); gửi lỗi thì báo Kế toán qua Zalo, không coi xếp hàng là đã gửi.
- Tài khoản Phòng Nhân sự trên app giữ quyền xem bảng công, danh sách nhân viên và tải lại bộ dữ liệu các tháng đã khoá; không còn nút thao tác.

## 5. Chặng làm

| Chặng | Nội dung | Ghi chú |
|---|---|---|
| 0, không code | Kiểm trên site: tháng 12 bao nhiêu người chấm công trên app, iPOS HRM còn chạy song song không; khai email Phòng Nhân sự; anh chốt 6 điểm mục 6 | Báo lại số liệu cho anh trước khi code |
| PR 1 | Gỡ ba chốt Phòng Nhân sự ở mục 2: Kế toán hoặc giám đốc làm được cả ba bước; email báo Phòng Nhân sự thành tin báo; kiểm tự động hồ sơ người mới trước khi tới người duyệt | Phiếu đang chờ Phòng Nhân sự trên site: bản vá chuyển sang chờ Kế toán, không mất phiếu |
| PR 2 | Quét dòng công cần sửa giao quản lý bộ phận; khoá kỳ theo ngày; bộ dữ liệu tính lương tự gửi; tài khoản Phòng Nhân sự chỉ xem | Ca kiểm: kỳ có dòng chưa sửa không khoá; mở lại và khoá lại gửi bản thay thế; tệp xuất thường không có lương |
| PR 3 | Báo nghỉ việc; đề xuất đổi lương, chức vụ, loại nhân viên có duyệt; đưa vào biến động | Vẽ ảnh duyệt trước khi code (màn mới) |

PR 1 và PR 2 có thể gộp nếu anh muốn deploy một lần.

## 6. Điểm anh cần quyết

1. **Trả lời Adecco:** chọn hướng Vagabond tự làm (máy làm, nội bộ duyệt), không trả thêm phí. Khuyên: có.
2. **Ai duyệt hồ sơ người mới thay Phòng Nhân sự:** A Kế toán hoặc giám đốc (khuyên; cần cho Kế toán xem giấy tờ người mới, hiện chỉ giám đốc xem được) hoặc B chỉ giám đốc.
3. **Khoá kỳ công:** A máy tự khoá vào ngày N tháng sau khi không còn dòng cần sửa, còn thì báo Kế toán (khuyên) hoặc B Kế toán bấm tay như nay. Cần anh cho ngày N theo hạn Adecco cần số (thường ngày 3 đến 5).
4. **Cách đưa dữ liệu cho Adecco:** A email tự gửi kèm tệp, giữ tài khoản chỉ xem (khuyên) hoặc B chỉ tài khoản chỉ xem, họ tự vào tải.
5. **Hợp đồng lao động:** ai soạn và ký (Adecco hay Vagabond). Nếu Vagabond, chặng sau thêm mẫu in hợp đồng từ dữ liệu onboard.
6. **Ngày tắt iPOS HRM:** sau khi chấm công trên app chạy đủ một kỳ công khớp số với iPOS.

## 7. Pháp lý cần giữ

- Không trừ lương để phạt (Bộ luật Lao động 2019, Điều 127). Vi phạm Công việc của ca chỉ trừ vào thưởng, KPI (đã chốt 08/12). Bảng công chỉ ghi số lần, số phút đi muộn; tính tiền là việc của bên tính lương theo hợp đồng lao động.
- Thử việc không gia hạn (Điều 25), báo kết quả khi hết thử việc (Điều 27): giữ như phiếu thử việc hiện có.
- Dữ liệu cá nhân: chỉ gửi Adecco cột cần để tính lương; ảnh khuôn mặt, vị trí, giấy tờ không rời app. Văn bản đồng ý dữ liệu chấm công đã có.
- Nghỉ việc: quản lý ghi ngày báo trước để đối chiếu thời hạn báo trước (Điều 35); máy chỉ nhắc, không tự kết luận.
