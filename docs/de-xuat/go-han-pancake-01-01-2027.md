# Gỡ hẳn Pancake: ERP là gốc của đơn, món và ảnh

Anh Việt 01/01/2027: "pancake là dẹp rồi nha, huỷ luồng nào liên quan đến pancake đi, phải làm ngay từ lõi của mình, erp, danh mục sản phẩm phải đồng bộ từ đó ra", "bàn với codex triệt để".

Ngoại lệ anh chốt cùng ngày: tin nhắn TikTok và Zalo cá nhân còn đi qua Pancake (`pancake_tin*.py`, `zalo_gd*.py`) tới khi có đường thay. Không đụng phần này. Facebook và Instagram đã đi thẳng Meta.

## Hiện trạng đo trên site 01/01/2027
- Đơn mới vào sổ đơn ERP (Vagabond So Don) từ 27/12/2026. Ô "Vẫn đọc đơn cũ trên Pancake" còn bật.
- Còn 18 đơn Pancake chưa giao, ngày nhận 01/01 tới 01/02/2027; 5 đơn còn phải thu. Có 4 vận đơn từ đơn Pancake hiện ra ngày 31/12, tức có thể vẫn có người lên đơn bên Pancake.
- 1.402 vận đơn cũ mang mã Pancake còn để mở; nhịp 5 phút vẫn đọc lại dần.
- Ảnh món (Item.image) không còn địa chỉ Pancake. Còn ở Pancake: 33 thẻ Bánh, 29 dòng mùa vụ, 43 dòng BTP bánh ổ, 3.328 dòng kiểm bánh, và danh mục nền viết cứng ở ba tệp trang khách.
- Sổ địa chỉ khách đã nhập xong từ Pancake (22.996 địa chỉ).

## Cách làm
1. **Một mô đun chuyển dữ liệu, chạy nền tới khi xong** (`chuyen_pancake.py`). Nơi DUY NHẤT ngoài phần tin nhắn còn được gọi mạng Pancake, và tự ngừng khi xong.
   - Đơn: chép đơn còn mở và đơn giao hay đổi trong 30 ngày vào sổ đơn ERP, GIỮ NGUYÊN mã số Pancake làm tên bản ghi, để vận đơn, hoá đơn, đơn web, nội dung chuyển khoản cũ vẫn khớp. Tính lại tổng theo phép của ERP; lệch với Pancake dù 1 đồng thì không chép, ghi tên đơn để người xem.
   - Ảnh: tải về, thu nhỏ bằng `anh_web.thu_nho_anh`, lưu tệp của ERP, rồi thay địa chỉ trong thẻ Bánh, mùa vụ, BTP, kiểm bánh. Món còn lấy bộ ảnh từ Pancake thì ảnh thành tệp đính kèm của món.
   - Chỉ khi mọi đơn còn mở đã chép xong mới tự tắt "Vẫn đọc đơn cũ trên Pancake".
2. **Cửa đơn** (`cua_don.qua`): mã đơn có trong sổ thì đọc, sửa ở sổ, kể cả mã số cũ. Ô đọc đơn cũ tắt thì không lượt nào ra mạng; đơn cũ không có trong sổ trả "không có đơn".
3. **Món, ảnh, mô tả**: chỉ đọc ERP (thẻ Bánh, hồ sơ món, tệp đính kèm món). Gỡ đẩy mã sang Pancake, nút Đồng bộ từ Pancake, `pancake_admin`, `pancake_sp`, đối soát mã, nhập địa chỉ.
4. **Khoá Pancake** không còn là điều kiện để lên đơn, gửi mã QR, xem đơn. Mã shop vẫn giữ: cần để đọc nội dung chuyển khoản cũ dạng `S<shop>O<đơn>T`.
5. **Chốt chặn máy**: ca kiểm quét cây cú pháp, mã nào ngoài danh sách được phép mà gọi địa chỉ Pancake là đỏ.

## Bản đã làm (v1347), khác đề xuất ở đâu
- Đơn chép vào sổ nhưng CHƯA ai thấy tới lúc bàn giao (`cua_don.doc_pancake`). Bàn giao: giữ khoá kéo đơn, đọc nốt đơn vừa đổi, tắt ô "Vẫn đọc đơn cũ trên Pancake" trong cùng giao dịch. Sau đó 14 ngày vẫn soi bên Pancake: đơn lên nhầm thì chép về và báo Sales, đơn ERP đã sửa thì không đè.
- Phạm vi: đơn giao từ 125 ngày trước tới 400 ngày sau, đơn sửa trong 30 ngày, và mọi đơn còn mở có người đụng tới trong một năm.
- Tổng khách phải trả giữ đúng số Pancake đã báo khách; lệch phép tính của ERP thì phần chênh vào giảm giá hay phụ thu của đơn, không bỏ đơn lại.
- Tiền ngân hàng ghi theo tên dòng sao kê của ERP nên nhịp dò tiền không cộng lại. Một lần chuyển ghi hai mã thì không tự chia.
- Quà QR: đơn mã số không được cấp trước đây, nay vẫn vậy.

## Muốn Codex phản biện
1. Giữ mã số Pancake làm tên bản ghi So Don: có chỗ nào phân nhánh theo `la_ma()` mà đơn cũ vào sổ sẽ đi sai đường (điểm, quà, tin cho khách, mã QR, hoá đơn)?
2. `quet_tien` dò sao kê theo cả mã cũ: làm sao để khoản Pancake đã ghi trên đơn không bị cộng lần hai và khách không nhận lại tin "đã nhận tiền"?
3. Đơn vừa chép xong mà bên Pancake có người sửa trước lúc tắt ô đọc đơn cũ: thứ tự khoá và đọc lại nào là đủ?
4. 1.402 vận đơn cũ còn mở: thôi đọc lại, giữ nguyên trạng thái, không tự đóng. Có luồng nào dựa vào lượt đọc lại này?
5. Luồng Pancake nào còn sót trong kho mã mà danh sách trên chưa nêu?
