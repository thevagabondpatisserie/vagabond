# Hoá đơn mua đã bị nhà cung cấp thay thế: sửa tận gốc

Anh Việt giao 29/12/2026: "Cái này sửa hoài vậy. Đã sửa mấy lần rồi. Bàn với Codex để sửa triệt để."
Mọi số hoá đơn, tên trong tài liệu này là ví dụ giả.

## Người dùng gặp gì
Nhà cung cấp xuất tờ 101 sai, rồi xuất tờ 105 loại "Thay thế" cho tờ 101. Trên hệ thống tờ nháp 101 vẫn nằm ở Đối chiếu mua, vẫn bị báo lệch với phiếu nhập, vẫn được cộng vào số hoá đơn nháp của nhà cung cấp, và vẫn ghi sổ được. Tờ 105 thì đã nối phiếu và ghi sổ xong.

## Các lần sửa trước và vì sao vẫn sót
| Ngày | Sửa gì | Chỗ còn sót |
|---|---|---|
| 22/07 | Không dựng hoá đơn mua từ tờ mang trạng thái "Bị thay thế", "Đã huỷ" (`minvoice_chung_tu.TT_KHOI_DUNG`) | Chỉ xét LÚC DỰNG. Tờ gốc về trước, lúc đó còn là "Gốc", nên hoá đơn mua đã dựng rồi |
| 23/09 v527 | Lượt kéo cập nhật trạng thái tờ gốc trên bảng M-Invoice; nối tờ thay thế về đơn BÁN | Chỉ sửa bảng trung gian, không chạm hoá đơn mua đã dựng. Phần nối tờ chỉ làm cho đầu ra |
| 17/11 v666 | Hoá đơn mua loại "Điều chỉnh" | Chủ động chừa loại "Thay thế" ra |

Ba lần đều đúng việc của nó, nhưng không lần nào xử hoá đơn mua ĐÃ DỰNG của tờ gốc.

## Gốc rễ, có ba lớp
1. **Hoá đơn mua giữ bản chép trạng thái lúc dựng** (`custom_trang_thai_hddt`), sau đó không ai cập nhật.
2. **Trạng thái tờ gốc chỉ đổi khi M-Invoice trả lại chính tờ đó trong cửa sổ kéo** (7 ngày, ban đêm 30 ngày, tính theo ngày phát hành). Tờ bị thay sau hơn 30 ngày thì mãi là "Gốc". Trong khi đó tờ thay thế luôn ghi rõ nó thay tờ nào (`hd_goc`), và phía mua chưa ai đọc ô này cho loại "Thay thế".
3. **Vài chỗ đọc hoá đơn mua nháp mà không bỏ tờ đã huỷ** (`ho_so_tt` cộng tiền nháp theo nhà cung cấp, `coc_app` bày tờ nháp để cấn cọc), nên kể cả huỷ tay thì tờ vẫn lộ ra ở đó.

## Số đo trên site 29/12/2026 (chỉ đọc)
- 18 tờ đầu vào loại "Thay thế" từ đầu năm có ghi tờ gốc.
- 5 tờ gốc từng thành hoá đơn mua: 1 kế toán đã huỷ, 1 vừa huỷ nháp hôm nay, **3 còn nháp chưa ai xử**.
- Trong 3 tờ đó, 2 tờ mà bảng M-Invoice vẫn ghi "Gốc" (đúng lớp 2).
- Chưa có tờ gốc nào đã ghi sổ mà còn hiệu lực bên cạnh tờ thay thế.

## Hướng sửa đề nghị
Một mô đun `vagabond/hd_thay_the.py`, một hàm `quet()` là nơi DUY NHẤT quyết định tờ nào hết hiệu lực.

1. **Nguồn sự thật**: tờ hết hiệu lực khi (a) M-Invoice ghi "Bị thay thế" hoặc "Đã huỷ", hoặc (b) có tờ "Thay thế" cùng mã số thuế người bán, trỏ đúng ký hiệu và số của nó. Trường hợp (b) thì ghi luôn "Bị thay thế" lên bảng M-Invoice. Đọc tờ gốc bằng đúng hàm đang dùng cho tờ điều chỉnh (`doc_hd_goc`, `chon_goc`), phải ra đúng MỘT ứng viên.
2. **Hoá đơn mua còn nháp** của tờ hết hiệu lực: máy đánh dấu huỷ nháp bằng cửa có sẵn `chung_tu.danh_dau_huy`, lý do ghi số tờ thay thế. Mọi màn đang bỏ tờ đã huỷ thì tự đúng theo, không phải dạy từng màn. Gỡ dấu huỷ được.
3. **Đã ghi sổ, hoặc đang làm chứng từ cho hồ sơ chi**: máy KHÔNG đụng. Báo Kế toán một lần, và màn Đối chiếu mua ghi rõ ở cả hai tờ.
4. **Tôn trọng người**: tờ máy đã xử được đóng dấu `vgb_to_thay_the`. Kế toán gỡ dấu huỷ thì máy không huỷ lại.
5. **Khi nào chạy**: sau mỗi lượt kéo (15 phút), lượt đêm, và nút Đồng bộ M-Invoice, TRƯỚC bước dựng chứng từ. Quét mọi tờ "Thay thế" không giới hạn ngày, nên dữ liệu cũ được xử ngay lượt đầu.
6. **Bịt lớp 3**: hai chỗ đọc nháp nêu trên bỏ tờ đã huỷ.
7. **Phép kiểm máy**: ca dựng đúng ba lớp ở trên (tờ gốc dựng trước, thay sau 37 ngày, bảng M-Invoice còn "Gốc"), đỏ trên mã cũ; ca bench chạy trên ERPNext thật.

## Muốn Codex phản biện
- A. Dùng dấu huỷ nháp có sẵn, hay thêm một trạng thái riêng mà mọi màn phải học?
- B. Có trường hợp nào khớp nhầm tờ gốc khi đã khớp mã số thuế, ký hiệu và số, đúng một ứng viên?
- C. Chuỗi thay nhiều lần (101 bị 105 thay, 105 bị 109 thay) và tờ thay thế tự nó đã huỷ thì nên xử thế nào?
- D. Còn chỗ nào đọc hoá đơn mua nháp mà tài liệu này bỏ sót?
