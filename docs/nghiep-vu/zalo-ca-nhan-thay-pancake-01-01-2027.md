# Đường thay Pancake cho Zalo cá nhân (đề xuất 01/01/2027)

Trạng thái: ngày 01/01/2027 anh Việt chọn THỬ đường B bằng một số phụ không có khách, sau khi đã biết rủi ro điều 4.7. Bản thử chạy tách khỏi app; chưa có lời cho nối số đang có khách. Phần "Khuyên chọn: A" bên dưới là đề xuất trước khi anh chọn. Chưa nối, chưa đổi kênh nào. Zalo cá nhân và TikTok vẫn qua Pancake tới khi có đường thay (anh Việt 01/01/2027).

## Câu hỏi
Zalo cá nhân không có API chính thức, Pancake cũng đăng nhập qua mã QR. Có nên tự viết phần đó để bỏ Pancake không?

## Điều đã kiểm
- [Thoả thuận Zalo](https://zalo.vn/dieukhoan) (hiệu lực 05/09/2026), điều 4.7 cấm đăng nhập bằng phần mềm bên thứ ba chưa được Zalo chấp thuận; điều 14.2 cho phép hạn chế, tạm khoá hoặc khoá tài khoản. Chưa tìm thấy bằng chứng Pancake được Zalo chấp thuận cho Zalo cá nhân, nên coi hai đường cùng loại rủi ro. Chưa có số liệu đường nào bị khoá nhiều hơn.
- Thư viện mở hay dùng là [zca-js](https://cdn.jsdelivr.net/npm/zca-js@2.2.0/README.md). Tác giả ghi tài khoản có thể bị khoá, và mỗi tài khoản chỉ một kết nối nghe tin: mở Zalo trên trình duyệt là kết nối dừng. [Danh sách lỗi](https://github.com/RFS-ADRENO/zca-js/issues) có báo ngắt kết nối mã 1006, lặp tin, không nhận được tin.
- Thư viện cần một tiến trình chạy liên tục giữ kết nối. Lịch mỗi phút của site không làm thay được, nên phải có máy chủ riêng, nơi giữ phiên đăng nhập, báo khi rớt, và người sửa khi Zalo đổi giao thức.
- App đã có Zalo OA chạy hai chiều trong Chat tư vấn khách (`zalo_oa.py`), lượng khách mỗi ngày ngang Zalo cá nhân. Nút Nhắn Zalo trên web đã trỏ về OA.
- Giới hạn của OA: khách phải nhắn trước; qua API chỉ nhắn tư vấn trong 7 ngày từ lần khách tương tác cuối (`CUA_SO_GIO`), sau đó phải dùng tin theo mẫu. Lịch sử chat cũ và nhóm chat cũ không chuyển sang.

## Ba đường
| Đường | Được | Mất |
|---|---|---|
| A. Dời khách sang Zalo OA | Đường Zalo cho phép, app có sẵn, nhiều Sales cùng trả lời | Khách phải nhắn OA một lần; không chủ động nhắn khách im quá 7 ngày; nhóm chat ở lại điện thoại |
| B. Tự viết cầu nối | Không phụ thuộc Pancake, khách không phải đổi gì | Vẫn trái điều 4.7; thêm máy chủ riêng; tự lo rớt kết nối; số đang chở khách mà bị khoá là mất kênh |
| C. Giữ Pancake | Không phải làm gì | Vẫn trả phí, vẫn trái điều 4.7 |

## Khuyên chọn: A, làm theo bước
1. Chat Zalo cá nhân của tiệm có câu mẫu mời khách sang OA kèm link. Người bấm gửi, chỉ gửi trong cuộc chat khách vừa nhắn, mỗi khách một lần. Máy không nhắn hàng loạt.
2. Khách nhắn OA thì xác định đúng khách trước, rồi mới gộp khung chat. Nhắn OA đơn thuần không kèm số điện thoại, nên `gop_kenh.goi_y` chưa gợi ý được. Cách có số: khách bấm chia sẻ số trên OA, hoặc Sales nối tay đúng hồ sơ. Có số rồi thì dùng phép gộp sẵn có, Sales xác nhận.
3. Đếm mỗi tuần: bao nhiêu khách của Zalo cá nhân đã nhắn OA, bao nhiêu còn chỉ nhắn số cá nhân. Khách chưa đối chiếu được là ai thì đếm riêng, không tính là đã chuyển.
4. Pancake chỉ ngừng khi đủ bốn điều:
   - TikTok có đường thẳng.
   - Khách còn lại ở Zalo cá nhân của tiệm có người trực trên điện thoại.
   - Từng chủ số Zalo riêng đã có đường thay, hoặc đồng ý thôi dùng chat riêng trong app và tự trực trên điện thoại. Kênh `zalo_rieng` chỉ có đường Pancake, chưa đồng ý thì vẫn giữ Pancake cho số đó.
   - Phần nhắn nhân viên từ Zalo giám đốc có đường khác hoặc được bỏ.

Zalo riêng của nhân viên: chủ số tự quyết có mời khách sang OA hay không; khoá riêng tư ở `chat_rieng.py` giữ nguyên.

## Nếu vẫn chọn B
- Thử trên một số phụ không có khách, ít nhất bốn tuần. Không thử trên số đang chở khách.
- Máy chủ riêng, phiên đăng nhập mã hoá, không nằm trong repo. Ghim đúng phiên bản thư viện.
- Một số chỉ một cầu nối: phải tắt Pancake của số đó trước khi bật.
- Giữ nguyên hội thoại cũ: app tìm hội thoại theo kênh, mã trang, mã khách và gửi theo `pc_hoi_thoai`. Mã của nguồn mới khác thì phải có bảng ánh xạ, không thì khách cũ thành cuộc chat mới, rời lịch sử, hồ sơ và đơn. Nghiệm thu: một khách cũ nhắn lại vẫn vào đúng cuộc chat, câu trả lời đi đường mới chứ không đi Pancake.
- Mã tin của nguồn mới khác mã Pancake, nên phải có khoá chống ghi trùng lúc chuyển. Mất phản hồi khi gửi thì dừng ở Chưa rõ, không gửi lại.
- Rớt kết nối quá 5 phút thì báo người trực; nối lại thì đối chiếu tin bị sót. Chưa chắc thư viện đọc bù được đủ, đây là điều phải đo ở bản thử.

## Chưa biết
- Khách có chịu chuyển sang OA không, và bao nhiêu phần trăm: chỉ đo được sau khi mời.
- Pancake xử lý thế nào khi Zalo khoá một tài khoản đang nối.
