# Phiếu trả trước dùng chung màn Hồ sơ thanh toán (29/12/2026)

Kế toán báo lần thứ hai: phiếu trả trước nhà cung cấp phải thao tác được như các khoản thanh toán khác. Anh Việt giao bàn với Codex và sửa tận gốc.

## Vì sao đã làm mà vẫn còn

Phiếu trả trước là Payment Entry, mở bằng `scrPayView` (`bep/04-tao-phieu.js`). Hồ sơ thanh toán là Vagabond Ho So TT, mở bằng `scrHoSoTTView` (`bep/19-ho-so-tt.js`). v837 chỉ cho màn thứ nhất **vẽ giống** màn thứ hai (thẻ đầu, chuỗi duyệt, khối gập), không thêm việc làm được. Sau đó màn hồ sơ có thêm Tiền đi từ (v1154), phiếu trả trước không có theo.

| Việc trên màn | Hồ sơ thanh toán | Phiếu trả trước trước v1187 |
|---|---|---|
| Đính uỷ nhiệm chi trước khi giám đốc duyệt | có, mọi bước | không: chỉ bước Đã duyệt chi, hoặc sau ghi sổ (`dinh_unc_sau` chặn phiếu chưa ghi sổ) |
| Gỡ uỷ nhiệm chi đính nhầm | có, trước ghi sổ | không |
| Tiền đi từ, Chọn tài khoản chi | có | chỉ một dòng chữ |
| Chuyển tiền tới: người nhận, số tài khoản, ngân hàng, nội dung | có | không hiện |
| Chọn tài khoản nhận | có, đổi sau duyệt thì giám đốc ký lại | không |
| Tạo nội dung chuyển khoản | có | không |
| Hoá đơn và chứng từ theo dòng | có | gập, chỉ có mã và tiền |
| Dò sao kê | có | tự hiện ở bước chuyển tiền |

## Hướng làm: một màn, hai nguồn dữ liệu

1. Máy chủ: mô đun mới `phieu_tra_truoc_app.py`. `doc_chi_tiet(name)` (gọi qua `ho_so_tt.chi_tiet`) trả đúng dạng `ho_so_tt._doc_chi_tiet` cho Payment Entry trả trước, kèm `ho_so.la_phieu_chi = 1` và phần riêng (đơn mua, đã cấn, lô đang giữ).
2. Màn: `scrHoSoTTView` vẽ cả hai. `scrPayView` gặp phiếu trả trước (`pvLaTraTruoc`) thì giao cho màn này. Bỏ `pvTheTraTruoc`, `pvChuoiDuyet` và phần vẽ riêng của v837, để không còn hai bản.
3. Nút: màn gọi đúng cửa của hồ sơ; máy chủ gặp mã phiếu trả trước thì chuyển sang mô đun mới. Khối chỉ trả trước mới có (hoá đơn về sau, gỡ hoá đơn, thêm chứng từ, thẻ đang nằm trong lô) giữ nguyên hàm đang chạy.
4. Phiếu chi khác (không phải trả trước) giữ màn cũ.

Màn mới: không. Bớt một màn.

## Cửa ghi

| Nút | Luật |
|---|---|
| Đính uỷ nhiệm chi | kế toán hoặc giám đốc, mọi bước trừ đã huỷ. Ghi vào `vgb_chi_unc`, khoá phiếu trước khi đọc ô. Không đổi bước, không ghi sổ. |
| Gỡ uỷ nhiệm chi | kế toán hoặc giám đốc, chỉ khi phiếu chưa ghi sổ. |
| Chọn tài khoản chi | kế toán, phiếu chưa ghi sổ. Đổi `paid_from` và `bank_account` cùng nhau, đúng công ty, tiền đồng, không phải quỹ tạm ứng. Phiếu trong lô thì theo luật v1180: chỉ nhận tài khoản sao kê cho thấy tiền đã ra. |
| Chọn tài khoản nhận | người lập, Thu mua, kế toán, phiếu chưa ghi sổ. Chỉ tài khoản đang mở của đúng nhà cung cấp. Phiếu trong lô thì phải bỏ khỏi lô trước. Đổi khi đã duyệt chi thì về Chờ giám đốc duyệt, chuỗi duyệt bỏ chữ ký cũ, báo ký lại. |
| Duyệt chi, Trả lại, Xác nhận hợp lệ | vẫn là workflow của Frappe. Gửi kèm dấu số tiền và nơi nhận người bấm đang nhìn; lệch với phiếu đã khoá thì bắt mở lại. |
| Tạo nội dung chuyển khoản | chỉ đọc, dùng chung `_noi_dung_ck` và `tep_lo`. |
| Xác nhận đã chuyển tiền | giữ nguyên `xac_nhan_da_chuyen`. |

Không mở đường ghi sổ mới. Giám đốc duyệt chi khi đã có uỷ nhiệm chi và sao kê thì kế toán **vẫn bấm** Xác nhận đã chuyển tiền. Từ v1195 máy tự ghi như hồ sơ thanh toán (v727), anh Việt chọn 29/12/2026.

Gõ tay tài khoản nhận: Payment Entry không có ô chữ, chỉ trỏ Bank Account, nên không bày nút Gõ tay. Nhà cung cấp chưa có tài khoản thì màn nói rõ phải khai ở đâu.

## Chưa nằm trong đợt này

- Thư báo nhà cung cấp cho phiếu trả trước: làm ở v1195, anh Việt chọn 29/12/2026.
- Xuất bộ hồ sơ gộp một PDF: giữ Xem bản in đầy đủ.

## Codex phản biện và cách xử (29/12/2026)

- Đổi tài khoản nhận đúng lúc giám đốc duyệt lô có thể thành ký vào tài khoản chưa xem: chặn đổi khi phiếu nằm trong lô, và cửa duyệt so dấu dưới khoá.
- Về Chờ giám đốc duyệt mà chuỗi duyệt còn hiện chữ ký cũ: `duyet_chi.dung_chuoi_duyet` bỏ dấu giám đốc, giữ dấu kế toán.

## Giữ một màn

Thêm việc mới cho hồ sơ thanh toán thì thêm vào `scrHoSoTTView`, phiếu trả trước có luôn. Ca `thu_tra_truoc_mot_man_1187` báo đỏ khi ai đó giấu một trong bốn việc chính khỏi phiếu trả trước hoặc dựng lại bộ vẽ riêng.
