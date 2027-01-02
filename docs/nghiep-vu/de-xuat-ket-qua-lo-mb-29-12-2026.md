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

## Chìa khoá: sao kê đã nối sẵn lô với đợt MB
Đo trên site 29/12/2026, chỉ đọc: cả 6 dòng tiền ra của lô từ 16/12 tới nay (gồm lô hai đợt) đều có trong nội dung **cả mã lô lẫn số tham chiếu MB 18 số**, đúng số in trên từng tờ UNC và trên bảng kết quả.

Vậy một dòng sao kê cho biết chắc: số tham chiếu này thuộc lô nào, đi từ tài khoản nào, ngày nào, bao nhiêu tiền. UNC cho biết: số tham chiếu này gồm những hồ sơ nào. Ghép hai nguồn là đủ, không cần đoán theo tổng tiền hay theo mã hồ sơ.

**Sổ đợt của lô** (bảng con mới của lô, không phải màn mới): mỗi dòng là một đợt, gồm số tham chiếu, dòng sao kê, tài khoản, ngày, số lệnh, các FT đã nhận. Khoá duy nhất theo số tham chiếu; một FT chỉ thuộc một đợt.

## Đề xuất (bản hai, sau phản biện của Codex)

### 1. Một chỗ thả tệp, máy tự xếp về đúng lô
- Nút [[Tải kết quả từ MB]] giữ nguyên chỗ trong lô, thêm cùng nút ở màn danh sách Lô chi MB. Không màn mới.
- Thả bao nhiêu tệp, của bao nhiêu lô cũng được. Máy xếp theo **số tham chiếu** đã có trong sổ đợt. Mã hồ sơ và số tiền là phép kiểm thêm, không dùng để chọn lô.
- Số tham chiếu chưa có trong sao kê (SePay chưa về): giữ tệp ở trạng thái chờ, sao kê về thì máy tự xếp tiếp. Không tự chọn "lô còn sống", nên UNC cũ của lô đã huỷ không vào nhầm lô mới.
- Trả lời một câu cho mỗi lô: "Lô A: đủ 20/20 UNC. Lô B: đã có từ trước. 1 tệp chờ sao kê".

### 2. Zip UNC là đủ, bảng kết quả thành tuỳ chọn
- Hồ sơ thuộc đợt nào lấy theo số tham chiếu trên UNC, nối thẳng tới dòng sao kê mang số đó. Tổng UNC của đợt bằng tiền của dòng chỉ là phép kiểm cuối; lệch hoặc trái nguồn thì chờ đối chiếu, không chia.
- Loại trùng FT trước khi cộng.
- Lệnh không có UNC sau khi tiền đã ra thì báo "chưa có UNC, kiểm trên MB", không kết luận là hỏng.
- Có bảng kết quả thì vẫn đọc, lưu vào đúng đợt của nó.

### 3. Tài khoản chi và ngày chi lấy theo đợt
- Tài khoản chi: ở bước [[Ghi nhận các dòng đã khớp]], hồ sơ thuộc đợt đi từ tài khoản khác thì máy điền đúng tài khoản đó, hiện rõ trong hộp xác nhận trước khi kế toán bấm.
- Chỉ áp cho loại hồ sơ mà `chon_tk_chi` đang nhận. Hồ sơ chi theo từng khoản (`tk_co` riêng), đang cấn ứng, đã giữ sao kê, đã có bút toán: giữ nguyên các chặn hiện có. Kiểm lại dưới khoá trong cùng giao dịch ghi nhận.
- Ngày chi: ngày tạo lệnh trên bảng của **chính đợt đó**, không có thì ngày dòng sao kê của đợt. Không dùng bảng của đợt khác.

### 4. Lập lô đúng ngay từ đầu
- Lúc lập lô, máy hiện tổng theo từng tài khoản chi. Muốn trả một phần bằng thấu chi thì chọn các hồ sơ đó, máy tách thành lô riêng, mã riêng, tệp MB riêng. Không còn gõ tay "DOT 2".

### 5. Máy nhắc đúng lúc
- Tiền của đợt đã ra mà còn thiếu UNC thì nhắc trong Việc cần làm của Kế toán, link mở thẳng lô, nói thiếu mấy tờ và 4 số cuối của số tham chiếu cần tải. Đủ thì tự tắt. Không gửi nhóm Zalo.

## Điều phải giữ
- Không tự ghi sổ. Không đính tờ nào khi số tham chiếu, mã, số tiền không khớp.
- Kiểm quyền và trạng thái của lô nhận, khoá theo thứ tự mã lô. Tải lại không đính trùng.
- Lô cũ chưa có sổ đợt: dựng từ sao kê khi mở, không sửa chứng từ đã ghi sổ. Không dựng được chắc chắn thì đi đường hiện tại.
- Không lưu số tài khoản người nhận lên lô.

## Thứ tự đề nghị
1. Sổ đợt, mục 1, 2, 5 và ngày chi theo đợt: một PR.
2. Tài khoản chi tự điền: PR riêng, ca bench đối chiếu tài khoản Có thật, gồm hồ sơ có `tk_co` riêng để chứng minh vẫn bị chặn.
3. Mục 4: làm sau khi hai PR trên chạy ổn.

## Phản biện của Codex vòng một, đã nhận cả bốn
| Góp ý | Đổi gì |
|---|---|
| Tự đổi nguồn chi không đúng cho hồ sơ có `tk_co` riêng | Giới hạn loại hồ sơ, giữ các chặn |
| UNC cũ có thể vào lô mới nếu xếp theo mã hồ sơ | Xếp theo số tham chiếu, chưa biết thì giữ chờ |
| Tổng tiền bằng nhau không chứng minh được đợt | Nối qua số tham chiếu trên sao kê, tổng chỉ để kiểm |
| Ngày của bảng đợt này áp nhầm đợt kia | Ngày lưu theo từng đợt |

## Câu hỏi cho Codex vòng hai
1. Dựa vào số tham chiếu trong nội dung sao kê có chỗ nào gãy (ngân hàng cắt nội dung, chuyển lại lệnh hỏng, dòng hoàn tiền)?
2. Sổ đợt nên là bảng con của lô hay suy ra mỗi lần đọc? Nguồn nào là sự thật khi sao kê bị huỷ?
3. Còn bước nào kế toán phải làm mà máy bỏ được nữa không?
