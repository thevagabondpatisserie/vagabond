# Sức khoẻ hệ thống trên Hôm nay của giám đốc: chỉ đưa lên việc cần người làm

Anh Việt 30/12/2026: "Lại lỗi nữa nè em. Bàn với codex xong rồi sửa triệt để đi".

## Vì sao sửa rồi mà màn vẫn đỏ
Sáu sự cố trên màn lúc 8:44 ngày 30/12, đọc từ nhật ký lỗi:

| Sự cố | Gốc | Xử ở đâu |
|---|---|---|
| Tin Zalo chưa chọn nhóm | Bản lên lúc 23:00 ngày 29/12 đã chuyển sang chuông app, từ đó không lặp lại. Màn đếm 24 giờ nên vẫn ghi Đang lỗi | v1229: lỗi của bản cũ chưa lặp lại thì vào nhóm theo dõi |
| Tin mang số tiền | "12 Đ. ..." (Đ. là Đường) bị coi là 12 đồng, cả dòng địa chỉ giao rơi khỏi tin Đơn web mới | v1229: số nhà trước "Đ." không phải tiền |
| Thông báo điện thoại | Máy chủ của Microsoft từ chối tin không có thời hạn giữ | v1214 |
| Bản tin cập nhật Zalo | Repo quá nhiều comment, đường đọc cũ bị cắt | v1214 |
| Tên khách | Meta không cho đọc hồ sơ của khoảng ba khách mỗi ngày | v1229: đọc tên ở danh sách người trong hội thoại |
| Tệp XML hoá đơn mua | M-Invoice trả mã 400 cho mọi tờ, chưa tờ nào tải được bằng đường này | Cần hỏi M-Invoice; tệp gửi qua email vẫn vào |

## Cách báo mới
1. Danh sách sự cố chỉ còn việc cần người của tiệm làm, và mọi lỗi mức Ảnh hưởng bán hàng, tiền.
2. Lỗi chỉ kỹ thuật xử được, và lỗi của bản cũ chưa lặp lại từ lúc cập nhật app, gom vào một dòng thu gọn. Không nhãn Mới, không làm chip tổng thành Có sự cố.
3. Lỗi đã thu gọn mà thành việc của người thì hiện ra ngoài và gắn Mới.
4. Vừa cập nhật app trong 30 phút thì lịch trễ một nhịp chưa phải sự cố. Lịch hỏng thật vẫn báo ngay.

## Điều phải giữ
- Lỗi mức nặng không bao giờ bị thu gọn, kể cả khi vừa cập nhật app.
- Việc giao cho Sales, Kế toán, Quản lý điểm bán không tự hết nhờ bản mới, vì bản mới không sửa hộ dữ liệu.
- Chuyện nào chỉ kỹ thuật làm, chuyện nào hết nhờ bản mới được khai rõ tên (`CHI_KY_THUAT`, `HET_NHO_BAN_MOI`). Không khai thì mặc định là việc của người (Codex rà 30/12).
- Trong 30 phút sau cập nhật, tác vụ có nhật ký hỏng chưa phục hồi vẫn báo ngay.
- Không đọc được giờ cập nhật app thì coi mọi lỗi là đang xảy ra.

## Câu hỏi cho người rà
1. Có lỗi nào cần người làm mà theo cách này lại bị thu gọn không?
2. Mốc cập nhật app lấy từ dòng `dong_bo_cau_truc` cuối trong Patch Log, cộng 10 phút cho máy cũ chạy nốt. Có trường hợp nào mốc này sai không?
3. Phép phân biệt "12 Đ. Tên đường" với số tiền có để lọt số tiền thật từ 10.000 đồng trở lên không?
