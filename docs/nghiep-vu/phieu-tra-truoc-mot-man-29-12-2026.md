# Phiếu trả trước dùng chung màn Hồ sơ thanh toán (29/12/2026)

Kế toán báo lần thứ hai: phiếu trả trước nhà cung cấp phải thao tác được như các khoản thanh toán khác. Anh Việt giao bàn với Codex và sửa tận gốc.

## Vì sao đã làm mà vẫn còn

Phiếu trả trước là Payment Entry, mở bằng `scrPayView` (`bep/04-tao-phieu.js`). Hồ sơ thanh toán là Vagabond Ho So TT, mở bằng `scrHoSoTTView` (`bep/19-ho-so-tt.js`). v837 chỉ cho màn thứ nhất **vẽ giống** màn thứ hai (thẻ đầu, chuỗi duyệt, khối gập), không thêm việc làm được. Sau đó màn hồ sơ có thêm Tiền đi từ (v1154), phiếu trả trước không có theo.

| Việc trên màn | Hồ sơ thanh toán | Phiếu trả trước hiện nay |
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

1. Máy chủ: mô đun mới `phieu_tra_truoc_app.py`. `chi_tiet(name)` trả đúng dạng `ho_so_tt._doc_chi_tiet` cho Payment Entry trả trước, kèm `ho_so.la_phieu_chi = 1` và phần riêng (đơn mua, đã cấn, lô đang giữ).
2. Màn: `scrHoSoTTView` vẽ cả hai. `scrPayView` gặp phiếu trả trước (`pvLaTraTruoc`) thì giao cho màn này. Bỏ `pvTheTraTruoc`, `pvChuoiDuyet` và phần vẽ riêng của v837, để không còn hai bản.
3. Nút: `hsHanh` có một bảng cửa theo loại chứng từ, cùng tên nút, cùng hộp hỏi. Khối chỉ trả trước mới có (hoá đơn về sau, gỡ hoá đơn, thêm chứng từ, thẻ đang nằm trong lô) giữ nguyên hàm đang chạy.
4. Phiếu chi khác (không phải trả trước) giữ màn cũ.

Màn mới: không. Bớt một màn.

## Cửa ghi

| Nút | Luật |
|---|---|
| Đính uỷ nhiệm chi | kế toán hoặc giám đốc, mọi bước trừ Bị trả lại và đã huỷ. Ghi vào `vgb_chi_unc`, khoá phiếu trước khi đọc ô. Không đổi bước, không ghi sổ. |
| Gỡ uỷ nhiệm chi | kế toán hoặc giám đốc, chỉ khi phiếu chưa ghi sổ. |
| Chọn tài khoản chi | kế toán, phiếu chưa ghi sổ. Đổi `paid_from` và `bank_account` cùng nhau, đúng công ty, tiền đồng, không phải quỹ tạm ứng. Phiếu trong lô thì theo luật v1180: chỉ nhận tài khoản sao kê cho thấy tiền đã ra. |
| Chọn tài khoản nhận | người lập, Thu mua, kế toán, phiếu chưa ghi sổ. Chỉ tài khoản đang mở của đúng nhà cung cấp. Đổi khi đã duyệt chi thì về Chờ giám đốc duyệt, báo ký lại. |
| Tạo nội dung chuyển khoản | chỉ đọc, dùng chung `_noi_dung_ck` và `tep_lo`. |
| Xác nhận đã chuyển tiền | giữ nguyên `xac_nhan_da_chuyen`. |

Không mở đường ghi sổ mới. Giám đốc duyệt chi khi đã có uỷ nhiệm chi và sao kê thì kế toán **vẫn bấm** Xác nhận đã chuyển tiền. Cho máy tự ghi như hồ sơ thanh toán (v727) là việc anh Việt chọn riêng.

Gõ tay tài khoản nhận: Payment Entry không có ô chữ, chỉ trỏ Bank Account, nên không bày nút Gõ tay. Nhà cung cấp chưa có tài khoản thì màn nói rõ phải khai ở đâu.

## Chưa nằm trong đợt này

- Thư báo nhà cung cấp cho phiếu trả trước: gửi ra ngoài, chờ anh Việt chọn.
- Xuất bộ hồ sơ gộp một PDF: giữ Xem bản in đầy đủ.

## Xin Codex phản biện

1. Đổi `paid_from` trên Payment Entry nháp đang ở giữa workflow: `doc.save()` hay ghi thẳng cột? Cần giữ dòng tham chiếu đơn mua, diễn giải và tỷ giá.
2. Đưa phiếu đã duyệt chi về Chờ giám đốc duyệt khi đổi tài khoản nhận: `dung_chuoi_duyet` đọc Comment Workflow, `lo_chi` giữ chữ ký theo bản lô. Còn nơi nào coi chữ ký cũ là còn hiệu lực?
3. Đính uỷ nhiệm chi trước duyệt có mở được cửa ghi sổ nào sớm hơn không (`chan_ghi_so_som`, `soat_ghi_so`, `lo_chi.ghi_nhan_khop`, Desk)?
4. Hai người cùng đính, cùng gỡ, cùng đổi tài khoản, cùng ghi sổ: thứ tự khoá có va với `bo_sao_ke_db` và lô không?
5. Màn chung có làm lộ dữ liệu cho người chỉ có ô Hồ sơ thanh toán (chỉ đọc), hay mất nút của người lập phiếu, Thu mua không?
6. Còn khác biệt nào giữa hai màn mà bảng trên bỏ sót?
