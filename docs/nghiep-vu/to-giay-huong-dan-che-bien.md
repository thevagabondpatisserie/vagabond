# Tờ giấy Hướng dẫn chế biến: luật ghi chặt

Anh Việt 22 và 23/12/2026: bếp ghi tay hướng dẫn, chụp ảnh, máy nhập nháp lên màn Hướng dẫn chế biến. Tờ phải chặt hơn và in được từ màn In giấy cho bếp. Định lượng ghi theo mẻ lớn bếp làm thật, không phải cỡ mẻ của công thức kế toán.

## Vấn đề của bản vẽ đầu
1. Ô để trống có hai nghĩa: không áp dụng, hoặc bếp quên. Hạn dùng sai nghĩa này thì tem in sai.
2. Hai mặt chụp rời nhau dễ ghép nhầm món.
3. Bước làm là chữ tự do: không biết bước nào dùng nguyên liệu nào, nguyên liệu có bị bỏ quên không.
4. Nhiệt độ, thời gian ghi chữ ("dưới 10 độ", "vừa chín") thì máy không dùng được.
5. Số cân mẻ lớn không tự kiểm được: không có tổng lấy ra, phần bỏ đi.
6. Không rõ ai ghi, ai kiểm; tờ chưa kiểm vẫn trông như tờ xong.

## Luật của tờ
- L1. Mỗi ô có ba trạng thái: có số, Không áp dụng (đánh dấu, ghi 0 hoặc gạch ngang), chưa ghi. Ô trống là chưa ghi, máy không suy đoán, tờ trả lại bếp.
- L2. Món, mã, số công thức, nguyên liệu in sẵn. Cả hai mặt mang cùng mã món và số công thức.
- L3. Mỗi nguyên liệu có số thứ tự; mỗi bước ghi số các nguyên liệu cho vào. Nguyên liệu không nằm trong bước nào là thiếu.
- L4. Bước làm: ghi Làm gì, số nguyên liệu cho vào, phút và nhiệt độ có đơn vị in sẵn, có ô dấu hiệu xong.
- L5. Cân mẻ lớn: tổng lấy ra, phần bỏ đi, phần dùng được, đều bằng gram.
- L6. Máy so tỷ lệ mẻ lớn với công thức kế toán theo từng dòng. Chỉ so dòng tương đương thật: cùng một mã, mỗi bên đúng một dòng, cùng họ đơn vị, không phải dòng tách (như chỉ lấy lòng trắng). Lệch quá 5% và quá 1 gram thì báo người duyệt, không tự sửa bên nào.
- L7. Hạn dùng ghi số giờ. Mốc tính giờ và nơi bảo quản bắt buộc chọn một. Hạn chính, trữ đông, sau rã đông ghi thêm bằng ngày bên cạnh để bắt đọc nhầm số. Có trữ đông thì phải có sau rã đông.
- L8. Có ít nhất một tiêu chí đo hoặc nhìn, và cách xử lý khi không đạt.
- L9. Sửa số: gạch ngang, ghi số mới cạnh bên, ký tắt. Không tô đè.
- L10. Người ghi và bếp trưởng ký. Lên máy luôn là Nháp; hạn dùng và bảo quản nằm chờ trên bản Nháp, tem giữ số cũ tới khi bếp trưởng đối chiếu và bấm Đã soát, lưu.
- L11. Dị ứng của nguyên liệu do máy suy từ công thức. Tờ chỉ hỏi nguy cơ lẫn vết.
- L12. In đen trắng đọc được, không dựa vào màu nền (luật giấy bếp v975). Mỗi món một tờ A4 hai mặt, ghi một lần.

## Phần app đi kèm
- Màn In giấy cho bếp: chọn món rồi in tờ có sẵn tên món và nguyên liệu; có tờ trống cho món mới. Mã: `giay_huong_dan.py`.
- Màn Hướng dẫn chế biến: Nạp từ công thức đang dùng nhân theo Mẻ chuẩn. Hệ số = Mẻ chuẩn (đã quy về đơn vị của công thức) chia lượng đầu ra công thức. Mẻ 5.000 gram trên công thức ra 1 kg là 5 lần. Gram với cái thì không quy đổi, máy báo để ghi lại. Mã: `me_lon.py`.
- Nhập tờ giấy: `nhap_to_giay.py` kiểm đủ ô rồi mới tạo bản Nháp. Hạn dùng, bảo quản nằm ở ô chờ soát, chưa ghi lên Món.

## Ô trên tờ và dữ liệu máy nhận
| Mục trên tờ | Khoá | Chưa ghi | Không áp dụng | Có giá trị |
|---|---|---|---|---|
| Hạn dùng từng chặng | `chang.<mã chặng>` | không gửi khoá | 0 (hạn chính không được phép) | số giờ, hoặc -1 cho câu dùng ngay |
| Tính từ lúc, Để ở | `moc`, `bao_quan` | không gửi | không có, luôn phải chọn | mã trong danh mục, hoặc Khác kèm chữ |
| Cách đựng, Dặn khách, Lẫn vết, Lưu ý | `dung`, `khach`, `vet`, `an_kieng` | không gửi | `"khong"` | danh sách mã |
| Rã đông | `ra_dong` | không gửi | `"khong"` | nơi rã đông kèm số phút |
| Cấp đông lại | `cap_dong_lai` | không gửi | Không được là một giá trị | có hoặc không |
| Số cân nguyên liệu | `nguyen_lieu[].can` | trống | 0 | gram |
| Ô chữ của bước, Dụng cụ | `buoc[]`, `dung_cu` | trống | `"-"` | chữ |
