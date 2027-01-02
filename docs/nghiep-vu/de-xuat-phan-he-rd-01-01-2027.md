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

Bổ sung 01/01/2027, anh Việt: bếp "chỉ cần ghi giấy rồi chụp thôi", xuất kho cũng ghi giấy, máy "tự lấy giấy ở trong nhóm Zalo cũng được" và "gợi ý được lần thử tiếp theo nên sửa công thức như thế nào dựa trên những cái công thức trước đấy". Vì vậy mạch dưới đây không bắt bếp bấm gì trên app.

1. **Tờ thử món.** Một tờ giấy cho một lần thử: tên món, nguyên liệu và số cân, cách làm khác lần trước, ra được bao nhiêu, năm hàng nếm đánh dấu (ngọt, chua, béo, nhân, vỏ), bếp trưởng chốt Đạt, Sửa tiếp hay Bỏ món. Sổ tay, giấy trắng cũng nhận: tối thiểu tên món, nguyên liệu và số cân.
2. **Lấy ảnh.** Mở rộng đường `giay_bep_zalo` đang đọc các nhóm đã được chọn, trong đó có nhóm Lab: thêm loại tờ `thu_mon`, khi nhận ra thì đọc bằng câu hỏi riêng cho tờ thử, dùng lại phần khớp mã và đổi đơn vị của `doc_so_cong_thuc`. Không giao nguyên ảnh cho bộ đọc sổ hiện có, vì nó coi cả ảnh là một bánh và lấy số ở cột đầu. Câu trả lời tách theo từng món trên ảnh, mỗi món có nhóm nguyên liệu riêng. Chưa tách chắc thì để ở mục Chờ xem lại. Không thêm nhóm, không đọc chữ trong chat. Nút chụp trên app giữ để dự phòng. Ảnh tờ thử giữ theo món thử, không xoá sau 14 ngày như giấy bếp.
3. **Xếp đúng món, đúng lần.** Tờ in sẵn mang mã riêng của lần thử đó, không chỉ mã món. Ảnh gửi lại cùng mã là bản chụp mới của cùng lần: phiếu xuất còn nháp thì cập nhật, đã ghi sổ thì giữ số cũ và nêu chỗ lệch. Hai mẻ cùng món là hai tờ, hai mã. Giấy trắng không có mã thì khớp theo tên món và ngày; có thể là tờ gửi lại hay khớp không chắc thì để ở mục Chờ xem lại, không tự thay, không tự thêm lần.
4. **Công thức.** Mỗi món thử nối với một phiếu Đề xuất công thức còn Nháp. Mỗi lần thử giữ bản chụp số đã đọc, máy so với lần trước và ghi chỗ khác nhau.
5. **Xuất kho.** Từ cột Cân thật và kho đã đánh dấu, máy soạn phiếu Xuất dùng nội bộ nháp, mục đích `rnd`. Chỉ lấy số ở cột có nhãn Cân thật; ô trống là thiếu, không bao giờ lấy số gợi ý hay số lần trước thay vào. Dòng đọc chưa chắc, chưa khớp mã hoặc chưa đổi được đơn vị thì KHÔNG nằm trong phiếu nháp mà chờ riêng, kèm ảnh cắt của tờ giấy; quản lý kho nhìn ảnh, sửa số hoặc xác nhận thì dòng mới vào phiếu. Nhờ vậy phần đã chắc vẫn ghi sổ được, không dừng cả phiếu. `xuat_noi_bo.ghi_so` không biết cảnh báo đọc ảnh, nên phải lọc trước `dung_nhap`. Quản lý kho vẫn là người ghi sổ, mỗi ngày một lượt. Bếp không lập phiếu.
6. **Gợi ý lần sau.** Xem mục 3.3.
7. **Món đạt.** Bếp trưởng đánh dấu Đạt và ký trên giấy. Máy điền sẵn Đề xuất công thức và Đề xuất món mới; người gửi vẫn là người bấm. Các thông tin chốt một lần lúc này: tên, size, công thức, dị ứng, bảo quản và hạn dùng, hộp, ảnh, câu tả vị, giá, kênh bán, ngày mở bán.
8. Tiền hàng thử của mỗi món và cộng theo tháng lấy từ phiếu xuất đã ghi sổ.

### 3.3 Máy gợi ý lần thử sau
- Đầu vào: mọi lần thử của món (số cân, cách làm, kết quả nếm), cộng công thức đang bán cùng loại của tiệm.
- Đầu ra: nhiều nhất hai chỗ nên đổi, số cũ thành số mới, lý do dẫn về đúng lần thử nào. Các nguyên liệu khác giữ nguyên để biết nhờ đâu mà khác.
- Máy chủ tính, không để AI tự tính: tỷ lệ so với tổng mẻ, chênh giữa hai lần, giá vốn. Gợi ý ra nguyên liệu không có trong công thức hoặc đổi quá xa các lần đã thử thì bỏ.
- Báo khi thử lại đúng công thức cũ: "Lần này giống lần 2, hôm đó chê quá ngọt".
- Mới có một lần thử, hoặc tờ không ghi kết quả nếm, thì nói chưa đủ dữ liệu, không gợi ý.
- Gợi ý chỉ in lên tờ thử lần sau. Bếp quyết định, cột Cân thật mới là số được ghi nhận.

### 3.4 Nơi khác làm thế nào
- Mondelez (Oreo): người đặt vị, chi phí, yêu cầu dinh dưỡng; máy đưa công thức; người nếm, kết quả nếm nạp lại để máy sửa tiếp. Theo Fast Company, đã dùng ở hơn 70 dự án, nhanh hơn hai tới năm lần; việc nếm vẫn do người làm. Nguồn: fastcompany.com/91248565
- Google thử với bánh quy: mỗi mẻ được chấm điểm, máy chỉnh lượng nguyên liệu cho mẻ sau; giai đoạn làm với đầu bếp mất 59 mẻ trong hai tháng. Nguồn: blog.google/technology/research/makings-smart-cookie
- AKA Foods: gom công thức cũ, kết quả nếm vào một kho, mỗi vòng nếm nuôi vòng sau, việc gì cũng chờ người duyệt. Nguồn: vegconomist.com, bài AKA Atlas
- Rút ra: giá trị nằm ở chỗ lần nào cũng có số cân đi kèm kết quả nếm. Tối ưu bằng thống kê như Google cần vài chục mẻ, tiệm thử vài lần một món nên dùng cách so các lần trước và đổi ít chỗ.

Màn mới: không. Chỗ mới là phân hệ `RD` và các ô nhập mới trên phiếu món thử đang có; anh Việt chọn trước khi làm.

## 4. Giữ nguyên
- Không đổi đường ghi sổ, tài khoản, người ghi sổ.
- Không chặn việc đang làm: thiếu lần thử, thiếu ảnh chỉ nhắc.
- Công thức thật chỉ sinh từ Đề xuất công thức đã duyệt.
- PR #1396 giữ phần sau khi có mã. Phân hệ R&D dừng ở lúc gửi đề xuất.

## 5. Chia đợt
- Đợt 1: nút phân hệ, tờ thử món, đọc ảnh từ nhóm Zalo thành các lần thử, soạn phiếu xuất nháp.
- Đợt 2: máy gợi ý lần sau và in lên tờ thử, điền sẵn hai đề xuất, tiền thử theo tháng. Cần có vài tờ thật đọc đúng ở đợt 1 rồi mới bật gợi ý.

## 6. Kết quả bàn
Vòng 1, Codex chỉ hai điểm, đã kiểm với mã và đều đúng: phiếu món thử không giữ được công thức con và size; Đề xuất món mới không có trạng thái nháp. Mục 3.2 đã sửa theo.

Các câu còn lại, hướng đề nghị:
1. Ai thấy phân hệ: người có vai đang xem được công thức, giữ nguyên phép kiểm quyền của từng ô. Không lấy phòng ban làm quyền, vì bếp trưởng có thể đứng tên ở phòng khác. Giá vốn chỉ hiện với vai đang được xem giá; người khác thấy lần thử và nguyên liệu, máy chủ không trả số tiền.
2. Người khác xem nháp công thức: hiện người lập chỉ thấy phiếu của mình, người duyệt thấy hết (`de_xuat_cong_thuc.danh_sach`). Giữ nguyên, bếp trưởng mở qua món thử bằng vai duyệt đang có.
3. Không trừ kho hai lần: mỗi lần thử giữ mã phiếu xuất của nó, soạn phiếu trong khoá dòng. Phiếu còn nháp thì mở lại đúng phiếu đó; đã ghi sổ thì muốn lấy thêm phải tạo phiếu bổ sung có chủ ý; đã bỏ hoặc huỷ thì soạn được phiếu khác.
4. Tiền hàng thử: cộng giá trị các phiếu xuất ĐÃ GHI SỔ nối với lần thử, không lấy số ước tính. Phiếu nháp ghi rõ chờ kho ghi sổ.
5. Lần thử để ở bảng con của món thử, mỗi dòng giữ bản chụp công thức; không lập thêm loại phiếu.
6. Ít thao tác: bếp chỉ ghi giấy và chụp.

Số đọc trên site ngày 01/01/2027: chưa có phiếu Xuất dùng nội bộ nào mục đích mẫu thử. Người R&D nhận ra theo phòng ban của tài khoản app.

Vòng rà phần giấy, Codex chỉ bốn điểm, đối chiếu mã đều đúng và đã đưa vào 3.2: một ảnh nhiều món, mã riêng cho từng lần thử, số đọc chưa chắc, tách cột Cân thật khỏi cột gợi ý. Khi viết mã, mỗi điểm phải có ca kiểm.
