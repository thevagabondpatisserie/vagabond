# Đề xuất: kết quả lô chi MB, thả tệp là máy tự xếp

Ngày 29/12/2026. Chỉ bàn thiết kế, chưa có mã. Tên hàm theo PR #1176 (`vagabond/lo_chi.py`).

## Chuyện đã xảy ra
Một lô 20 lệnh chuyển làm hai đợt: 18 lệnh từ tài khoản chính, 2 lệnh từ tài khoản thấu chi. Kế toán tải hai bảng kết quả, một bảng đúng, một bảng của lô khác. Máy giữ bảng đọc sau, là bảng nhầm.

Bốn chỗ người phải tự nhớ, tự chọn, nên sẽ còn nhầm:
1. Mở đúng lô rồi mới tải tệp.
2. Chọn đúng tệp trong thư mục Tải về, tên các tệp chỉ khác dãy số.
3. Tải đủ hai loại (bảng kết quả và zip UNC), đủ cho mọi đợt.
4. Nhớ đổi tài khoản chi của từng hồ sơ khi tiền đi từ thấu chi.

PR #1176 cảnh báo khi đã nhầm ở việc 2, và mở đường cho việc 4. Đề xuất này bỏ hẳn bốn việc.

## Hiện máy cần gì để ghi nhận
Đọc `ghi_nhan_khop`, `_xet_gop`, `chia_gop`: hồ sơ được ghi nhận khi giám đốc đã duyệt, có UNC, và có dòng sao kê đúng số. Bảng kết quả chỉ góp thêm: lệnh hỏng, ngày tạo lệnh, số tham chiếu lô. Từng tờ UNC đã có mã hồ sơ, số tiền, mã FT và số tham chiếu (`doc_unc_mb`).

## Đề xuất

### 1. Một chỗ thả tệp, máy tự xếp về đúng lô
- Nút [[Tải kết quả từ MB]] giữ nguyên chỗ trong lô, thêm cùng nút ở màn danh sách Lô chi MB. Không màn mới.
- Thả bao nhiêu tệp, của bao nhiêu lô cũng được. Máy đọc mã hồ sơ trong từng bảng, từng tờ UNC, tìm lô rồi lưu.
- Trả lời một câu cho mỗi lô: "Lô A: đủ 20/20 UNC. Lô B: đã có từ trước. 1 tệp không đọc được".
- Hồ sơ từng nằm ở lô đã huỷ rồi vào lô mới: chọn lô theo số tham chiếu đã biết, không có thì lô còn sống. Vẫn hơn một lô thì hỏi, không đoán.

### 2. Zip UNC là đủ, bảng kết quả thành tuỳ chọn
- Tập UNC cùng một số tham chiếu là một đợt. Tổng của đợt đúng bằng một dòng sao kê thì biết chắc hồ sơ nào đi ở dòng nào, kể cả hai hồ sơ cùng số tiền, chỗ `xep_nhieu_dong` hiện phải bỏ cuộc.
- Lệnh không có UNC sau khi tiền của đợt đã ra thì báo "MB chưa có UNC, kiểm trên MB", không kết luận là hỏng.
- Có bảng kết quả thì vẫn đọc như nay.

### 3. Tài khoản chi lấy theo tiền thật
- Dòng sao kê đã biết tiền ra từ tài khoản nào. Trong [[Ghi nhận các dòng đã khớp]], hồ sơ nào sao kê cho thấy đi từ tài khoản khác thì máy điền đúng tài khoản đó, hiện rõ trong hộp xác nhận trước khi kế toán bấm.
- Chỉ áp cho tài khoản đang bật của cùng công ty, đã gắn tài khoản sổ cái. Kế toán vẫn là người bấm ghi sổ, có dấu vết.

### 4. Lập lô đúng ngay từ đầu
- Lúc lập lô, máy hiện tổng theo từng tài khoản chi. Muốn trả một phần bằng thấu chi thì chọn các hồ sơ đó, máy tách thành lô riêng, mã riêng, tệp MB riêng. Không còn gõ tay "DOT 2".

### 5. Máy nhắc đúng lúc
- Tiền của lô đã ra mà còn hồ sơ thiếu UNC thì nhắc trong Việc cần làm của Kế toán, link mở thẳng lô, nói thiếu mấy tờ. Đủ thì tự tắt. Không gửi nhóm Zalo.

## Điều phải giữ
- Không tự ghi sổ. Không đính tờ nào khi mã, số tiền không khớp.
- Tệp thả ở lô này mà thuộc lô khác: kiểm quyền và trạng thái của lô nhận, khoá theo thứ tự mã lô.
- Tải lại không đính trùng, hai người cùng tải không mất tờ.
- Không lưu số tài khoản người nhận lên lô.

## Thứ tự đề nghị
1. Mục 1, 2 và 5 trong một PR: bỏ ba việc phải nhớ.
2. Mục 3: chạm tài khoản ghi sổ, PR riêng, ca bench đủ Nợ Có.
3. Mục 4: làm sau khi hai mục trên chạy ổn.

## Câu hỏi cho Codex
1. Chỉ có UNC, không có bảng, thì chỗ nào trong `chia_gop`, `phan_cua_ho_so`, `ghi_nhan_khop`, `ngay_chi_lo` yếu đi hay sai ngày ghi sổ?
2. Tự điền tài khoản chi theo sao kê ở bước ghi nhận: có đường nào ghi sai tài khoản Có, hay lách bước duyệt của giám đốc không?
3. Xếp tệp theo mã hồ sơ: trường hợp nào vào nhầm lô (lô huỷ, hồ sơ trả nhiều lần, phiếu trả trước, tạo lại tệp)?
4. Dùng số tham chiếu của UNC để tách đợt có chắc hơn "18 GD, DOT 2" không? Khi hai nguồn trái nhau thì tin nguồn nào?
5. Có cách nào triệt để hơn, bớt thao tác hơn nữa không? Mục nào nên bỏ?
