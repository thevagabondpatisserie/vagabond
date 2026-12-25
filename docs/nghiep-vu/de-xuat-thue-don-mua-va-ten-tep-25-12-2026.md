# Đề xuất: dòng thuế trên đơn mua và quy ước tự đổi tên tệp toàn app

Ngày 25/12/2026. Tài liệu bàn, chưa có mã. Tên, mã, số trong tài liệu là ví dụ.

## Anh Việt đã chốt (không bàn lại)
1. Đơn mua hàng luôn có dòng thuế, không bao giờ ẩn. Đơn không thuế thì chọn thuế suất "Không chịu thuế (KCT)".
2. Tệp tải lên ở mọi nơi trong app được hệ thống tự đổi tên theo quy ước, như giấy tờ căn cước ở Hồ sơ nhân sự đang làm.
3. Tên phải chuyên nghiệp khi nhìn trên màn và dùng được cho sao lưu.
4. Khối tệp trên đơn mua tên là "Hồ sơ của đơn hàng".
5. Màn soạn đơn từ báo giá nằm trong Đơn mua hàng đang có. Hệ thống soạn, Thu mua kiểm rồi lưu nháp.

## Phần A. Thuế trên đơn mua

### Hiện trạng đọc từ mã và site
- `scrDonMuaXem` (`16-mua-hang.js`) chỉ vẽ dòng "Thuế và phí" khi số khác 0. Đơn không thuế và đơn quên thuế nhìn giống hệt nhau.
- Site có bốn mẫu thuế mua còn dùng của công ty đang chạy: 10%, 8% (mặc định), 5%, và một mẫu tên "Không chịu thuế GTGT (0%)" không có dòng thuế nào. Tên mẫu này trộn hai chuyện khác nhau: không chịu thuế và thuế suất 0%.
- Có đơn mua không thuế mà cũng không chọn mẫu nào, tức là chưa ai trả lời câu "đơn này thuế mấy phần trăm".
- `thue_don_mua.theo_mau_dau_phieu` đã có cờ `vgb_thue_theo_mau` để mẫu đầu phiếu thắng mẫu thuế riêng của món.

### Đề xuất
- A1. Một hàm máy chủ `thue_hien(doc)` trả về nhãn thuế suất, tiền thuế, trạng thái. Danh sách, chi tiết, bản in, bước soạn từ báo giá cùng đọc hàm này.
- A2. Các lựa chọn: `10%`, `8%`, `5%`, `0%`, `Không chịu thuế (KCT)`. KCT và 0% là hai lựa chọn riêng, tiền thuế đều là 0 đ.
- A3. Trạng thái thứ sáu `Chưa chọn thuế suất`, tô vàng, cho đơn không có mẫu và không có tiền thuế. Hệ thống không tự suy ra KCT từ số 0. Không chặn lưu nháp.
- A4. Báo giá không ghi thuế thì để "Chưa chọn thuế suất" cho Thu mua chọn. Nhà cung cấp là cá nhân hoặc có đánh dấu không chịu thuế thì gợi ý KCT, vẫn cần người xác nhận.
- A5. Báo giá có nhiều thuế suất: mỗi món một thuế suất, phần tổng gom theo từng thuế suất. Một thuế suất thì chỉ hiện một ô cho cả đơn.
- A6. Báo giá ghi "đã gồm thuế" thì tách ngược từ tổng, lệch làm tròn ghi rõ, không tự sửa đơn giá.
- A7. Thuế trên đơn mua là dự kiến. Hoá đơn của nhà cung cấp mới là căn cứ ghi sổ, đề xuất này không đổi đường ghi sổ. Đơn cũ đã xác nhận không bị sửa, chỉ đổi cách hiện.
- A8. Thuế thu nhập cá nhân khấu trừ của cá nhân là việc khác, không gộp vào dòng thuế GTGT.

## Phần B. Tự đổi tên tệp toàn app

### Hiện trạng
- Hồ sơ nhân sự đã có luật tên (`ho_so_nhan_su.ten_tep`): `<ten-khong-dau>-cccd-1.jpg`. Giữ nguyên.
- `tep_dinh_kem.py` là cổng chung, nhưng tên lưu là `vgbtep-<tên gốc>-<mã phiên>`, vẫn mang tên gốc lung tung.
- Khoảng mười lăm chỗ ở `public/js/bep` gọi thẳng `upload_file`, cộng Desk, cộng các hàm máy chủ tự tạo `File`.
- Frappe v16 ghi tệp xuống đĩa trong `File.before_insert`, nên hook `before_insert` chạy sau là đã muộn để đổi tên trên đĩa.
- Hai tệp trùng nội dung dùng chung một đường dẫn trên đĩa.

### Quy ước
```
<mã chứng từ>_<loại giấy>_<đối tác>_<số thứ tự>.<đuôi>
DMH-000001_bao-gia_cong-ty-in-mau_1.pdf
DMH-000001_hop-dong_cong-ty-in-mau_1.pdf
PNK-000002_anh-hang-nhan_nha-vuon-mau_3.jpg
```
- Mã chứng từ đứng đầu để giấy của cùng một đơn nằm cạnh nhau khi mở bản sao lưu. Mã đã có ngày.
- Không dấu, chữ thường (trừ mã), không khoảng trắng, đối tác cắt tối đa 40 ký tự, cả tên tối đa 120.
- Trên màn hiện chữ có dấu: dòng chính "Báo giá", dòng phụ là tên tệp đã đổi.
- Loại giấy lấy từ MỘT bảng (doctype, ô, loại do màn gửi). Không biết thì `chung-tu` hoặc `anh`. Người dùng đổi loại thì tên hiển thị đổi theo.

### Đề xuất
- B1. Một hàm thuần `ten_tep_chuan(ma, loai, doi_tac, stt, duoi)` và một bảng loại giấy.
- B2. Điểm áp: mở rộng lớp `File` qua `extend_doctype_class`, đổi tên trong `set_file_name`, trước khi ghi đĩa. Chỉ áp cho doctype có trong bảng. Lỗi khi đặt tên thì giữ tên gốc và ghi Error Log, không bao giờ làm hỏng lượt tải.
- B3. Giữ tên gốc ở ô riêng `vgb_ten_goc` để tra lại và cho các chỗ khớp theo tên tệp.
- B4. Chứng từ chưa có mã lúc tải (cổng `nap_tam`, Hồ sơ thanh toán): lưu tên tạm, tới `gan_vao` mới đặt tên chính thức. Chỉ đổi tệp trên đĩa khi đúng một dòng File dùng đường dẫn đó và mọi ô giữ đường dẫn được cập nhật cùng lượt; không thì chỉ đổi `file_name`.
- B5. KHÔNG đổi tên: thư điện tử nhận về (Communication), tệp hệ thống tự sinh đã có tên theo luật riêng (chấm công, bản tải từ m-invoice, bộ đối soát), Hồ sơ nhân sự, tệp nén của ngân hàng.
- B6. Tệp công khai không được mang tên khách, tên đối tác hay mã chứng từ, và phải có đoạn ngẫu nhiên, vì tên theo quy ước là tên đoán được. Ảnh chứng từ đang ở dạng công khai (ảnh nhận hàng, nộp quỹ, chuyển kho) thì từ nay lưu riêng tư.
- B7. Tệp cũ: không đổi trên đĩa, không sửa đường dẫn đã ghi vào chứng từ. Trên màn chỉ hiện tên đẹp tính từ cùng hàm B1.
- B8. Nút "Tải cả bộ" ở Hồ sơ của đơn hàng: tệp nén theo mã đơn, bên trong dùng tên theo quy ước cho cả tệp cũ.
- B9. Ca kiểm chốt: không còn nơi nào tự đặt tên tệp ngoài bảng; thêm chỗ tải mới mà chưa khai loại giấy thì đỏ.

## Thứ tự làm
1. Hàm tên tệp, hàm thuế, Hồ sơ của đơn hàng, soạn đơn từ báo giá.
2. Các màn tải tệp còn lại, theo nhóm: kho, kế toán, bán hàng, bếp.
3. Ảnh chứng từ công khai chuyển sang riêng tư cho tệp mới.
