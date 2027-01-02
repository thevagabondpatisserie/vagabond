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
- A3. Lựa chọn thuế lưu ở ô riêng `vgb_thue_chon` trên đơn mua: `chua-chon`, `10`, `8`, `5`, `0`, `kct`, `nhieu`. Không suy ra lựa chọn từ số tiền thuế hay từ mẫu đang gắn. `chua-chon` tô vàng, không chặn lưu nháp.
- A3b. Nguyên tắc chung: ô lựa chọn thuế thắng MỌI đường tự điền của ERPNext. Có ba đường: `set_taxes()` gắn mẫu 8% mặc định, `append_taxes_from_item_tax_template()` thêm thuế từ mẫu món, `validate_item_tax_template()` thay mẫu của dòng bằng mẫu khai trên món. Lớp mở rộng của Purchase Order dựng mẫu, bảng thuế và thuế từng dòng chỉ từ `vgb_thue_chon` và từ ô `vgb_thue_dong` trên từng món, chặn cả ba đường trên trước khi tính tổng. `chua-chon` thì không có dòng thuế nào và không mẫu nào trên dòng.
- A3c. Ca bench bắt buộc, với món khai sẵn mẫu 8%: chưa chọn; KCT cả đơn; một dòng KCT cạnh một dòng 8%; mỗi ca lưu, đọc lại, lưu lần hai, xác nhận, số không đổi. Đơn cũ không có ô lựa chọn thì chạy như hiện nay.
- A4. Báo giá không ghi thuế thì để `chua-chon`. Nhà cung cấp là cá nhân hoặc có đánh dấu không chịu thuế thì gợi ý KCT, người dùng xác nhận.
- A5. Một nơi quyết định chế độ, máy chủ ép lại mỗi lần lưu:
  - một thuế suất, kể cả 0% và KCT: gắn mẫu đầu phiếu, bật `vgb_thue_theo_mau`, thuế riêng của món bị bỏ;
  - nhiều thuế suất: tắt `vgb_thue_theo_mau`, bỏ mẫu đầu phiếu, lưu mẫu thuế trên từng dòng; món KCT trong đơn nhiều suất dùng mẫu thuế món KCT riêng;
  - KCT và 0% dùng hai mẫu khác nhau. Mẫu "Không chịu thuế GTGT (0%)" hiện có đổi vai thành KCT, thêm mẫu 0%.
- A6. Giá đã gồm thuế: giữ nguyên đơn giá báo giá, bật `included_in_print_rate`. Màn KHÔNG tự tính tổng riêng: gọi máy chủ dựng đơn bằng chính ERPNext rồi so `grand_total` và `rounded_total` với tổng trên báo giá. Lưu xong đọc lại và so lần nữa. Lệch thì hiện số lệch, không ghi "khớp".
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
- B2. Tách hai thứ: TÊN HỒ SƠ (tên người dùng nhìn thấy, tên khi tải về, tên trong bộ sao lưu) và TÊN TRÊN ĐĨA (đường dẫn). Quy ước áp cho tên hồ sơ, lưu ở ô riêng `vgb_ten_ho_so`. `file_name` và `file_url` giữ nguyên nên không làm hỏng chỗ nào đang đọc tên cũ.
- B3. KHÔNG đổi tên trên đĩa của tệp đã lưu, kể cả lúc `gan_vao`: thao tác trên đĩa không lùi được cùng cơ sở dữ liệu.
- B4. Tên hồ sơ đặt khi tệp được gắn vào chứng từ, bằng một bước chạy sau khi `File` được lưu hoặc được gắn. Nhờ vậy phủ cả Desk, `save_file`, sao chép đính kèm và tệp trùng nội dung. Hai dòng `File` chung một đường dẫn vẫn có hai tên hồ sơ theo hai chứng từ. Lỗi đặt tên thì giữ tên gốc, ghi Error Log, không làm hỏng lượt tải.
- B5. Tên gốc vẫn còn ở `file_name`. Các chỗ đang khớp, chống trùng, dọn rác theo `file_name` (`DAU_TEP`, `DAU_BBTT`, `hoa_don_thu._dinh`, hậu tố `-NCC.pdf`, uỷ nhiệm chi theo lô) không phải đổi. Ca kiểm giữ nguyên hành vi các chỗ này.
- B6. Mọi màn hiện, tải về và gửi đi đọc tên qua một hàm `ten_hien(file)`: có tên hồ sơ thì dùng, không thì tên gốc. Đường tải về trả tên hồ sơ và kiểm quyền đọc chứng từ. Hồ sơ nhân sự giữ luật tên đang có.
- B7. Tệp cũ được đặt tên hồ sơ bằng một lượt chạy nền chia nhỏ, không đụng tệp trên đĩa.
- B8. Sao lưu có hai loại, không trộn:
  - bản sao lưu phục hồi của Frappe Cloud: giữ như cũ, dùng khi hỏng hệ thống;
  - BỘ HỒ SƠ cho người đọc: tệp nén xếp thư mục theo năm, tháng, loại chứng từ, mã chứng từ, bên trong là tên hồ sơ, kèm bảng danh mục (mã, loại giấy, đối tác, tên hồ sơ, tên gốc). Tệp dùng cho hai đơn thì có mặt ở cả hai thư mục.
- B9. Ảnh chứng từ đang công khai: việc riêng, làm sau. Phải gắn dòng `File` vào đúng chứng từ và ô trước (`vxUpAnh`, `nhan_hang.tao_phieu`), kiểm bằng tài khoản khác người tải, rồi mới chuyển riêng tư. Vì tên trên đĩa không đổi nên quy ước mới không làm đường dẫn công khai dễ đoán hơn hiện nay.
- B10. Ca kiểm chốt: chỗ tải mới mà chưa khai loại giấy trong bảng B1 thì đỏ.

## Thứ tự làm
1. Đơn mua: dòng thuế, soạn đơn từ báo giá, Hồ sơ của đơn hàng, hàm tên hồ sơ.
2. Tên hồ sơ cho mọi màn còn lại và cho tệp cũ.
3. Bộ hồ sơ sao lưu theo tháng.
4. Ảnh chứng từ công khai chuyển sang riêng tư.
