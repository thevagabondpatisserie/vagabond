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
| Chốt công thức | Sản xuất, Đề xuất công thức (`DXCT`), chụp trang sổ máy đọc | Không lấy được từ phiếu thử. Đã có nháp, ảnh sổ, công thức con, lượng theo size (`de_xuat_cong_thuc.py`) |
| Xin mã món | Sản xuất, Đề xuất món mới (`DXMON`) | Không lấy được từ phiếu thử. Không có nháp: `de_xuat_mon.gui` tạo phiếu là vào Chờ Kế toán và báo ngay |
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
Phiếu `Vagabond Gia Thu` là hồ sơ của món thử: ý tưởng, các lần thử, kết quả nếm, tiền hàng. Nội dung công thức KHÔNG giữ ở đây, vì phiếu này chỉ có dòng nguyên liệu phẳng (`gia_von_tam.chuan_phieu`), không có công thức con và lượng theo size. Công thức nằm ở một phiếu Đề xuất công thức còn Nháp, nối với món thử.

1. Trạng thái: Ý tưởng, Đang thử, Chờ nếm, Đạt, Tạm gác. Ý tưởng chỉ cần tên và một ảnh hoặc một dòng ghi.
2. Công thức: chụp trang sổ hoặc nhập như Đề xuất công thức hiện nay, máy lưu Nháp. Mỗi món thử một nháp, dùng suốt các lần thử.
3. Lần thử: ngày, số mẻ, ảnh, nhận xét, kèm bản chụp nội dung công thức lúc đó để xem lại lần trước khác gì.
4. Bấm "Lấy hàng để thử": máy soạn phiếu Xuất dùng nội bộ nháp, mục đích `rnd`, từ nguyên liệu của lần thử. Quản lý kho vẫn ghi sổ như hiện nay. Nguyên liệu chưa có mã thì mở Yêu cầu mua hàng phát sinh điền sẵn.
5. Bếp trưởng nếm: Đạt, Sửa tiếp, Tạm gác, kèm một câu nhận xét.
6. Đạt thì phiếu Đề xuất công thức nháp đã đủ nội dung, người làm R&D xem lại rồi bấm gửi. Đề xuất món mới mở biểu mẫu điền sẵn tên, thành phần, size; người đề xuất điền giá từng size rồi tự bấm gửi. Máy không tự gửi phiếu nào.
7. Mỗi món thử thấy đã tốn bao nhiêu tiền hàng, cộng theo tháng.

Màn mới: không. Chỗ mới là phân hệ `RD` và các ô nhập mới trên phiếu món thử đang có; anh Việt chọn trước khi làm.

## 4. Giữ nguyên
- Không đổi đường ghi sổ, tài khoản, người ghi sổ.
- Không chặn việc đang làm: thiếu lần thử, thiếu ảnh chỉ nhắc.
- Công thức thật chỉ sinh từ Đề xuất công thức đã duyệt.
- PR #1396 giữ phần sau khi có mã. Phân hệ R&D dừng ở lúc gửi đề xuất.

## 5. Chia đợt
- Đợt 1: nút phân hệ, mở quyền thẻ Món thử cho R&D, nối lấy hàng vào món thử.
- Đợt 2: nối nháp công thức, lần thử, nếm duyệt, mở sẵn hai đề xuất, tiền thử theo tháng.

## 6. Kết quả bàn
Vòng 1, Codex chỉ hai điểm, đã kiểm với mã và đều đúng: phiếu món thử không giữ được công thức con và size; Đề xuất món mới không có trạng thái nháp. Mục 3.2 đã sửa theo.

Các câu còn lại, hướng đề nghị:
1. Ai thấy phân hệ: người có vai đang xem được công thức, giữ nguyên phép kiểm quyền của từng ô. Không lấy phòng ban làm quyền, vì bếp trưởng có thể đứng tên ở phòng khác. Giá vốn chỉ hiện với vai đang được xem giá; người khác thấy lần thử và nguyên liệu, máy chủ không trả số tiền.
2. Người khác xem nháp công thức: hiện người lập chỉ thấy phiếu của mình, người duyệt thấy hết (`de_xuat_cong_thuc.danh_sach`). Giữ nguyên, bếp trưởng mở qua món thử bằng vai duyệt đang có.
3. Không trừ kho hai lần: mỗi lần thử giữ mã phiếu xuất của nó, soạn phiếu trong khoá dòng. Phiếu còn nháp thì mở lại đúng phiếu đó; đã ghi sổ thì muốn lấy thêm phải tạo phiếu bổ sung có chủ ý; đã bỏ hoặc huỷ thì soạn được phiếu khác.
4. Tiền hàng thử: cộng giá trị các phiếu xuất ĐÃ GHI SỔ nối với lần thử, không lấy số ước tính. Phiếu nháp ghi rõ chờ kho ghi sổ.
5. Lần thử để ở bảng con của món thử, mỗi dòng giữ bản chụp công thức; không lập thêm loại phiếu.
6. Ít thao tác: bắt buộc duy nhất là tên món. Lần thử mới chép từ lần trước.
