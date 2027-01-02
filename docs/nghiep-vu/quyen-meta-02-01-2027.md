# Quyền của mã kết nối Meta: rà một lần cho đủ (02/01/2027)

Anh Việt 02/01/2027: rà hết danh sách quyền còn lại, đối chiếu tài liệu Meta, đề xuất thêm việc làm được, để tạo mã một lần thay vì làm tới làm lui.

Phạm vi: bảng "Chỉ định quyền" khi tạo mã cho người dùng hệ thống của ứng dụng Meta nội bộ. Ứng dụng chỉ đọc và ghi tài sản của chính tiệm. Bảng có 32 quyền: 15 đã cấp (khoá sẵn, không bỏ được), 17 chưa cấp.

## Tích thêm 11 quyền

| Quyền | Để làm gì | Tình trạng trong app | Ghi chú theo tài liệu Meta |
|---|---|---|---|
| leads_retrieval | Khách điền form quảng cáo vào thẳng Madeleine | PR 1502 | Đi kèm ads_management, pages_manage_ads, pages_show_list, pages_read_engagement |
| pages_manage_ads | Đi kèm quyền trên | PR 1502 | Cần pages_show_list |
| pages_read_user_content | Đọc bình luận, bài khách gắn thẻ Trang, đánh giá trên Trang | Màn Bình luận đã có, Facebook đang báo thiếu quyền | Cần pages_show_list |
| pages_manage_engagement | Trả lời bình luận Facebook | Màn Bình luận đã có | Cần pages_read_user_content |
| instagram_manage_comments | Trả lời, ẩn bình luận Instagram; đọc bài khách nhắc tên tiệm | Màn Bình luận đã có phần trả lời | Tài khoản mình sở hữu thì mức Standard đủ |
| read_insights | Số người xem từng bài Facebook | so_bai_dang.py đã có, đang thiếu quyền | Cần pages_read_engagement |
| instagram_manage_insights | Số người xem bài, story Instagram; đọc số công khai của tài khoản doanh nghiệp khác | so_bai_dang.py đã có phần bài | Cần instagram_basic |
| catalog_management | Đẩy món, ảnh, giá, còn bán từ ERP sang danh mục sản phẩm Meta | Chưa có | Cần business_management, danh mục phải gán cho người dùng hệ thống |
| page_events | Báo đơn chốt trong Messenger về Meta đúng cuộc chat từ quảng cáo | Chưa có. meta_don_that.py đang gửi đơn theo số điện thoại đã băm | Tài liệu đòi mức Advanced; đã có Advanced cho pages_messaging thì nộp đơn được duyệt tự động |
| whatsapp_business_manage_events | Như trên cho WhatsApp | Chưa có | Cần whatsapp_business_management, mức Advanced như trên |
| instagram_shopping_tag_products | Gắn thẻ bánh vào bài Instagram đăng từ app | Chưa có | Chỉ chạy khi tài khoản có Instagram Shop được duyệt. Không gắn được trong story. Chưa kiểm tiệm có đủ điều kiện không |

## Không tích 6 quyền

| Quyền | Vì sao |
|---|---|
| instagram_manage_contents | Chỉ để xoá bài, story, reel. App không có việc xoá bài; lộ mã là mất bài |
| instagram_branded_content_brand, instagram_branded_content_ads_brand, facebook_branded_content_ads_brand | Hợp tác trả phí với người sáng tạo nội dung. Tiệm chưa chạy qua app, cần thì làm trong Trình quản lý quảng cáo |
| threads_business_basic | Chỉ lấy mã tài khoản Threads để chạy quảng cáo Threads, Meta cấm dùng việc khác. Đăng và đọc Threads đi bằng mã Threads riêng |
| manage_app_solution | Cho công ty làm phần mềm bán lại dịch vụ WhatsApp |

## Việc mới đề xuất (chưa làm, chờ anh chọn)

1. Danh mục sản phẩm Meta lấy từ ERP. Hiện danh mục nối từ Pancake trống (0 món), danh mục còn lại có 24 món. Có danh mục đúng thì chạy được quảng cáo tự hiện đúng món khách đã xem trên web, món hết tự tắt.
2. Báo đơn chốt trong chat về Meta theo đúng cuộc chat, để quảng cáo nhắn tin tối ưu theo đơn mua thay vì theo số tin nhắn. Messenger và WhatsApp làm được; Instagram cần quyền instagram_manage_events không có trong bảng, và Meta chưa cho tối ưu theo đơn mua ở Instagram. Phải tránh báo trùng với meta_don_that.py.
3. Khách bình luận hỏi giá, hỏi bánh: máy nhắn riêng một tin để mở cuộc chat. Meta cho đúng một tin, trong 7 ngày. Facebook dùng pages_messaging đã có; Instagram thêm instagram_manage_comments và mức Advanced.
4. Gom bài khách gắn thẻ, nhắc tên tiệm vào màn Bình luận để cảm ơn và xin dùng ảnh.
5. Số người xem của vài tiệm bánh khác (số công khai: người theo dõi, lượt thích, bình luận) đưa vào gợi ý bài hằng tuần.

## Gán tài sản, làm TRƯỚC khi tạo mã

Quyền trong mã chỉ có tác dụng trên tài sản đã gán cho người dùng hệ thống. Anh Việt chọn "Gán đủ cho cả hai tiệm" ngày 02/01/2027, đã gán:
- danh mục sản phẩm 24 món: quyền đầy đủ, vì quyền cơ bản không thêm, sửa được món;
- Pixel web đang dùng: quyền xem;
- Instagram Vagabond: thêm Hoạt động trong cộng đồng (bình luận);
- Trang Sonneto: thêm Hoạt động trong cộng đồng, Thông tin chi tiết. Phải mở ở doanh nghiệp Sonneto, mục Đối tác, trước khi gán được.

Chưa gán: Instagram Sonneto, Meta đòi đăng nhập Instagram.

Quyền đọc khách điền form (mục "Quyền truy cập dữ liệu khách hàng tiềm năng") của các Trang Vagabond đang để mặc định, không phải thêm gì. Ai tuỳ chỉnh mục này về sau thì phải thêm người dùng hệ thống vào danh sách.

## Kiểm sau khi dán mã mới

1. Gửi đi: từ Madeleine trả lời một cuộc chat thử của tiệm trên từng kênh Facebook, Instagram của Vagabond và Sonneto. Tin vào không chứng minh được mã mới, vì tin vào đi bằng khoá ứng dụng, chỉ tin gửi đi mới dùng mã. Trước khi tính đạt, xem nguồn gửi của từng kênh: kênh đang qua Pancake, hoặc Sonneto còn mã riêng cũ trong Cài đặt, thì tin thử thành công mà không đi qua mã mới. Chỉ đạt khi tin đi thẳng qua Meta bằng mã Trang lấy từ mã mới và bên thử nhận được.
2. Tin khách mới vẫn vào Madeleine trên các kênh đó.
3. Màn Bình luận hết báo thiếu quyền Facebook; lượt đọc số 05:24 có số Facebook, Instagram.
4. Đọc thử khách đã điền của một form bằng mã mới, không chỉ liệt kê được form; rồi bật kênh Form quảng cáo trước 12/01/2027 và so tổng số khách với Meta Business Suite.
5. Mã cũ chỉ thu hồi sau khi bốn việc trên đạt. Tới lúc đó mã cũ vẫn dùng được, dán lại là quay về như trước.

## Kết quả thử sau khi dán mã mới (02/01/2027, mã lưu lúc 19:13)

Đọc trên site thật bằng System Console, commit 0, chỉ gọi GET lên Meta, không in mã, không in nội dung khách.

| Việc thử | Kết quả |
|---|---|
| Quyền trong mã (/me/permissions) | 28 quyền đều granted: đủ 26 quyền của bảng, thêm instagram_manage_contents và public_profile |
| Trang mã đọc được (/me/accounts) | Trang Vagabond và Trang Sonneto, đều có MESSAGING, MODERATE, ANALYZE, CREATE_CONTENT, đều kèm Instagram |
| Nguồn gửi | Facebook, Instagram của cả hai tiệm đi thẳng Meta; Sonneto không khai mã riêng nên dùng chung mã mới |
| Đăng ký nhận tin Trang | Còn nguyên ở cả hai Trang |
| Đọc cuộc chat Facebook, Instagram | Được, cả hai tiệm |
| Đọc bình luận, số liệu | Được ở Facebook và Instagram của cả hai tiệm |
| Đọc khách điền form của Vagabond | Được, form đang chạy trả về đủ ô khách điền |
| Danh mục sản phẩm, tài khoản quảng cáo, WhatsApp | Đọc được |

Gửi đi (đếm lúc 19:32 ngày 02/01): từ khi dán mã mới, Facebook và Instagram của Vagabond đều đã có tin trả lời khách ở trạng thái Đã gửi, không có tin lỗi. Sonneto chưa có tin gửi đi nào; cùng mã, cùng đường gửi.

Chưa thử: gửi đi ở Sonneto, đăng bài, trả lời bình luận, sửa danh mục. Trang Sonneto không có MANAGE_LEADS, form của Sonneto hiện chưa lấy nên chưa cần.

## Nguồn

- Danh sách quyền: https://developers.facebook.com/documentation/development/permissions.md
- Form quảng cáo: https://developers.facebook.com/documentation/ads-commerce/marketing-api/guides/lead-ads/retrieving
- Sự kiện từ tin nhắn: https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging.md
- Gắn thẻ sản phẩm: https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/product-tagging.md
- Bình luận Instagram: https://developers.facebook.com/documentation/instagram-platform/comment-moderation.md
- Nhắn riêng từ bình luận: https://developers.facebook.com/documentation/business-messaging/messenger-platform/discovery/private-replies
- Mức truy cập: https://developers.facebook.com/docs/graph-api/overview/access-levels
