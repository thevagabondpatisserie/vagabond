# Tách phân hệ Bán hàng thành hai ô: Đơn hàng và Sales, Thu ngân POS

Anh Việt chốt tách ngày 29/12/2026 và giao Claude bàn với Codex cách chia. Tệp này là bảng chia để Codex phản biện trước khi viết mã.

## Bài toán
Phân hệ Bán hàng đang có 23 ô, năm nhóm. Sales (chat, đơn đặt, sỉ) và thu ngân (bán tại quầy, nộp tiền cuối ca) làm việc khác nhau mà phải tìm ô của mình trong cùng một màn.

## Nguyên tắc
1. Chia theo người bấm hằng ngày, đọc từ cột "Ai" trong `vagabond/so_tay/ban-hang.md`.
2. Không đổi quyền của ai, không đổi màn nào bên trong, không đổi địa chỉ màn.
3. Hai bên cùng dùng hằng ngày thì ô nằm ở cả hai phân hệ, vẫn là một màn. Máy đã cho một ô có nhiều `vi_tri` (Công nợ phải thu đang ở Bán hàng và Kế toán).
4. Khoá `BH` và địa chỉ `/phan-he-ban-hang` giữ cho phân hệ Đơn hàng và Sales. Phân hệ mới khoá `TN`, địa chỉ `/phan-he-thu-ngan-pos`.

## Bảng chia đề nghị

### Đơn hàng và Sales (`BH`), 15 ô
| Nhóm | Ô |
|---|---|
| Đơn khách | Madeleine (HTK), Đơn hàng (QLDT), Kiểm bánh hôm nay (KBD, chung), Đơn event, bánh công ty (EVT), Đơn bánh thiết kế riêng (DDT), Tặng quà khách VIP (TQV) |
| Bánh sỉ | Đơn sỉ web (BSI), Khách sỉ web (BSIKH), Công nợ phải thu (CN), Quản lý hợp đồng mua bán (HDG) |
| Tiền của khách | Số dư trả trước của khách (SODU), Danh sách phiếu hoàn tiền (PHHUY, chung), Đơn còn treo (DTREO, chung) |
| Menu và khuyến mãi | Biên tập menu (BTM), Chương trình khuyến mãi - combo (KM) |

### Thu ngân POS (`TN`), 11 ô
| Nhóm | Ô |
|---|---|
| Bán tại quầy | Tính tiền - hoá đơn bán hàng (POS), Kiểm bánh hôm nay (KBD, chung), Đơn giao của quầy (DGQ, có thẻ Thu tại quầy), Thông tin đặt bàn (DATBAN), Khách sự kiện (KSK), Mã OTP quản lý (OTP) |
| Cuối ca, đối soát | Biên nhận nộp tiền mặt (BNTM), Đơn còn treo (DTREO, chung), Đối soát chuyển khoản (DSCK), Danh sách phiếu hoàn tiền (PHHUY, chung), Sổ hàng tặng (SOTANG) |

## Chỗ phải giữ
- Kiểm bánh ai cũng vào được. Bếp, Kho chỉ thấy đúng ô này trong Bán hàng. Nếu để KBD ở cả hai thì họ thấy hai phân hệ cùng một ô. Đề nghị: phân hệ `TN` không hiện khi người đó chỉ có KBD trong phân hệ.
- Trang Kiểm bánh có nút lùi về `/phan-he-ban-hang`: vẫn chạy.
- Ô tìm, ghim, đếm số việc, bảng quyền theo bộ phận: một ô ở hai phân hệ không được hiện hai lần, không đổi quyền.
- PR #1228 đang mở thêm quyền theo bộ phận cho các ô này. PR này không đổi khoá ô nên hai bên không đụng nhau về luật quyền.

## Câu hỏi cho Codex
1. Có ô nào đặt sai bên không? Đặc biệt: Sổ hàng tặng, Đối soát chuyển khoản, Khách sự kiện, Thông tin đặt bàn, Số dư trả trước, Biên tập menu.
2. Ba ô chung (KBD, DTREO, PHHUY) có đúng không, có nên bớt hoặc thêm (ví dụ Số dư trả trước, Đơn hàng cho quầy)?
3. Luật ẩn `TN` khi chỉ có KBD: có cách gọn và chắc hơn không?
4. Chỗ nào trong mã đang ngầm coi mỗi ô chỉ thuộc một phân hệ, hoặc ngầm coi POS nằm trong `BH`?
