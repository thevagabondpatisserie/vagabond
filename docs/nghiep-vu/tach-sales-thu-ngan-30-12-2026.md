# Tách phân hệ Bán hàng thành hai ô: Đơn hàng và Sales, Thu ngân POS

Anh Việt chốt tách ngày 29/12/2026 và giao Claude bàn với Codex cách chia. Tệp này là bảng chia đã bàn với Codex, làm ở v1218.

## Bài toán
Phân hệ Bán hàng đang có 23 ô, năm nhóm. Sales (chat, đơn đặt, sỉ) và thu ngân (bán tại quầy, nộp tiền cuối ca) làm việc khác nhau mà phải tìm ô của mình trong cùng một màn.

## Nguyên tắc
1. Chia theo người bấm hằng ngày, đọc từ cột "Ai" trong `vagabond/so_tay/ban-hang.md`.
2. Không đổi quyền của ai, không đổi màn nào bên trong, không đổi địa chỉ màn.
3. Hai bên cùng dùng hằng ngày thì ô nằm ở cả hai phân hệ, vẫn là một màn. Máy đã cho một ô có nhiều `vi_tri` (Công nợ phải thu đang ở Bán hàng và Kế toán).
4. Khoá `BH` và địa chỉ `/phan-he-ban-hang` giữ cho phân hệ Đơn hàng và Sales. Phân hệ mới khoá `TN`, địa chỉ `/phan-he-thu-ngan-pos`.

## Bảng chia

### Đơn hàng và Sales (`BH`), 18 ô
| Nhóm | Ô |
|---|---|
| Đơn khách | Madeleine (HTK), Đơn hàng (QLDT), Kiểm bánh hôm nay (KBD, chung), Đơn event, bánh công ty (EVT), Đơn bánh thiết kế riêng (DDT), Tặng quà khách VIP (TQV), Thông tin đặt bàn (DATBAN, chung), Khách sự kiện (KSK, chung) |
| Bánh sỉ | Đơn sỉ web (BSI), Khách sỉ web (BSIKH), Công nợ phải thu (CN), Quản lý hợp đồng mua bán (HDG) |
| Tiền của khách | Số dư trả trước của khách (SODU, chung), Danh sách phiếu hoàn tiền (PHHUY, chung), Đơn còn treo (DTREO, chung), Sổ hàng tặng (SOTANG, chung) |
| Menu và khuyến mãi | Biên tập menu (BTM), Chương trình khuyến mãi - combo (KM) |

### Thu ngân POS (`TN`), 12 ô
| Nhóm | Ô |
|---|---|
| Bán tại quầy | Tính tiền - hoá đơn bán hàng (POS), Kiểm bánh hôm nay (KBD, chung), Đơn giao của quầy (DGQ, có thẻ Thu tại quầy), Thông tin đặt bàn (DATBAN, chung), Khách sự kiện (KSK, chung), Mã OTP quản lý (OTP) |
| Cuối ca, đối soát | Biên nhận nộp tiền mặt (BNTM), Đơn còn treo (DTREO, chung), Đối soát chuyển khoản (DSCK), Danh sách phiếu hoàn tiền (PHHUY, chung), Số dư trả trước của khách (SODU, chung), Sổ hàng tặng (SOTANG, chung) |

## Chỗ phải giữ
- Kiểm bánh ai cũng vào được. Bếp, Kho chỉ thấy đúng ô này trong Bán hàng. Nếu để KBD ở cả hai thì họ thấy hai phân hệ cùng một ô. Vì vậy phân hệ `TN` (cờ `an_khi_chi_co`) không hiện khi người đó chỉ có KBD trong phân hệ.
- Nút lùi của trang Kiểm bánh về đúng phân hệ vừa mở, mặc định `/phan-he-ban-hang`.
- Ô tìm, ghim, đếm số việc, bảng quyền theo bộ phận: một ô ở hai phân hệ không được hiện hai lần, không đổi quyền.
- PR #1228 đang mở thêm quyền theo bộ phận cho các ô này. PR này không đổi khoá ô nên hai bên không đụng nhau về luật quyền.

- Bảng quyền theo bộ phận xếp mỗi ô dưới một phân hệ chính là `vi_tri` đầu tiên, chọn cả phân hệ cũng theo đó. Phân hệ chính là `BH` với KBD, SODU, PHHUY, DTREO; là `TN` với DATBAN, KSK, SOTANG. Dưới tên ô có dòng "Cũng hiện ở ...". Quyền vẫn tính theo từng ô: được ô nào thì thấy ô đó ở cả hai phân hệ.

## Codex góp ý, đã nhận cả bốn
1. Số dư trả trước cần ở cả hai: thu ngân cũng lập phiếu nạp, khoản nạp tại quầy tính vào chốt ca.
2. Thông tin đặt bàn, Khách sự kiện cần ở cả hai: sổ tay ghi Sales cùng dùng.
3. Sổ hàng tặng cần ở cả hai: Sales tra đơn tặng mình lập.
4. Chốt phân hệ chính của ô chung cho bảng quyền: mục ngay trên.
