# Phân hệ R&D trên app: bản bàn với Codex

Anh Việt giao ngày 01/01/2027: "phân hệ R&D đang không có nút phân hệ nào ở trên app mà phần này sử dụng hàng để test mỗi ngày. Rồi ý tưởng cũng ra từ đây... bàn với Codex về việc lên nút phân hệ R&D cho nhân viên". Tệp này là tài liệu bàn, chưa phải phương án anh đã duyệt. Chưa viết mã.

## 1. Bài toán
Người làm R&D cần ghi được trong một chỗ: đang thử món gì, hôm nay lấy hàng nào ra thử, thử tới lần mấy, nếm ra sao, tốn bao nhiêu, và món đạt thì chuyển sang bán mà không gõ lại.

## 2. Cái đã có trên app (đọc trên main c8b759f810)

| Việc của R&D | Chỗ đang có | Vướng gì |
|---|---|---|
| Thử công thức, tính giá | Kế toán, Giá vốn tạm tính, thẻ Món thử (R&D): `gia_von_tam.ds_thu`, doctype `Vagabond Gia Thu` | Nằm trong phân hệ Kế toán, mở theo `coQuyenGvt`; gói Quản lý sản xuất không có vai này. Chưa có lần thử, kết quả nếm, trạng thái |
| Lấy hàng ra thử | Xuất kho, Xuất dùng nội bộ, mục đích `rnd` "Mẫu thử, nghiên cứu công thức" (`xuat_noi_bo.py`), chi phí 627, bộ phận gợi ý Sonneto Lab | Phiếu không nối với món thử, phải chọn lại từng nguyên liệu |
| Mua hàng lạ để thử | Đặt hàng, Yêu cầu mua hàng phát sinh (ô `RND`, `RnD Purchase Request`) | Tên ô không nói là của R&D, mục đích là chữ tự do |
| Chốt công thức | Sản xuất, Đề xuất công thức (`DXCT`), chụp trang sổ máy đọc | Không lấy được từ phiếu thử |
| Xin mã món | Sản xuất, Đề xuất món mới (`DXMON`) | Không lấy được từ phiếu thử |
| Sau khi có mã | PR #1396 `mon_moi.py`: thẻ món, việc mở bán theo bộ phận | Đang chờ duyệt, chưa có phần việc của R&D |
| Ghi ý tưởng món | Chưa có. Mục Ý tưởng của Kế hoạch marketing là ý tưởng bài viết | |

Phòng ban: trong danh mục có `Sonneto Lab` đang dùng; `Research & Development` (mẫu sẵn của ERPNext) đang tắt. Mã đã coi Sonneto Lab là nơi chịu chi phí thử. Đề nghị dùng đúng phòng ban này, không lập thêm phòng ban R&D.

## 3. Đề nghị

### 3.1 Nút phân hệ R&D trên trang chủ
Thêm phân hệ khoá `RD` vào `PHAN_HE`, địa chỉ `/phan-he-rd`. Các ô là ô đang có, dùng nhiều `vi_tri` như lượt tách Thu ngân POS (v1218). Không vẽ màn thứ hai cho việc nào.

| Nhóm | Ô |
|---|---|
| Món đang thử | Món thử (mở thẳng thẻ Món thử của Giá vốn tạm tính), Hàng dùng thử (mở Xuất dùng nội bộ, chọn sẵn mục đích mẫu thử) |
| Xin hàng | Yêu cầu mua hàng, Yêu cầu điều chuyển nội bộ, Yêu cầu mua hàng phát sinh |
| Chuyển sang bán | Đề xuất công thức, Đề xuất món mới, Danh mục công thức |

### 3.2 Mở rộng phiếu món thử thành mạch từ ý tưởng tới bán
Một món thử là một phiếu `Vagabond Gia Thu`, thêm:
1. Trạng thái: Ý tưởng, Đang thử, Chờ nếm, Đạt, Tạm gác. Ý tưởng chỉ cần tên và một ảnh hoặc một dòng ghi.
2. Lần thử: mỗi lần có ngày, số mẻ, nguyên liệu lúc đó, ảnh, nhận xét. Lần sau chép từ lần trước, chỉ sửa chỗ đổi.
3. Bấm "Lấy hàng cho lần thử này": máy soạn phiếu Xuất dùng nội bộ nháp từ nguyên liệu của lần thử, qua `xuat_noi_bo.dung_nhap`. Quản lý kho vẫn ghi sổ như hiện nay. Nguyên liệu chưa có mã thì soạn vào Yêu cầu mua hàng phát sinh.
4. Bếp trưởng nếm: Đạt, Sửa tiếp, Tạm gác, kèm một câu nhận xét.
5. Đạt thì máy soạn sẵn Đề xuất công thức và Đề xuất món mới ở dạng nháp. Kế toán vẫn duyệt như cũ.
6. Mỗi món thử thấy đã tốn bao nhiêu tiền hàng, cộng theo tháng.

Màn mới: không. Chỗ mới là phân hệ `RD` và các ô nhập mới trên phiếu món thử đang có; anh Việt chọn trước khi làm.

## 4. Giữ nguyên
- Không đổi đường ghi sổ, tài khoản, người ghi sổ.
- Không chặn việc đang làm: thiếu lần thử, thiếu ảnh chỉ nhắc.
- Công thức thật chỉ sinh từ Đề xuất công thức đã duyệt.
- PR #1396 giữ phần sau khi có mã. Phân hệ R&D dừng ở lúc gửi đề xuất.

## 5. Chia đợt
- Đợt 1: nút phân hệ, mở quyền thẻ Món thử cho R&D, nối lấy hàng vào món thử.
- Đợt 2: lần thử, nếm duyệt, soạn sẵn hai đề xuất, tiền thử theo tháng.

## 6. Nhờ Codex trả lời
1. Bảng mục 2 có đọc sai chỗ nào không, còn sót màn nào của R&D không? Chỉ rõ tệp, dòng.
2. Mở rộng `Vagabond Gia Thu` có đúng chỗ không, hay nên bắt đầu từ Đề xuất công thức vì nó đã có ảnh sổ, mẻ và công thức con? Chọn một và nêu lý do.
3. Ai được thấy phân hệ: theo phòng ban Sonneto Lab, theo vai đang có, hay cả hai? Thẻ Món thử hiện giá vốn, mở cho nhân viên bếp thì có cần giấu cột tiền không?
4. Lấy hàng cho lần thử: cách nào để bấm hai lần, sửa lần thử sau khi đã soạn phiếu, hoặc phiếu xuất bị bỏ thì không trừ kho hai lần và không tính tiền sai?
5. Nguyên liệu mỗi lần nên giữ ở bảng con hay phiếu riêng? Cách nào nhẹ hơn mà không mất lịch sử?
6. Có cách nào ít thao tác hơn cho người thử mỗi ngày không? Bỏ được phần nào của mục 3.2?
