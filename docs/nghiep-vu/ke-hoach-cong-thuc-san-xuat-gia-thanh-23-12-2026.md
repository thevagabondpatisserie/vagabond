# Kế hoạch: máy lo công thức, sản xuất, giá thành (bản bàn với Codex)

Trạng thái: **đề xuất để bàn, chưa code, không merge**. Soạn 23/12/2026 trên main a07efac (v993).
Số tiền và tên người không ghi ở đây vì repo công khai.

## 1. Vấn đề và mục tiêu

Kế toán giá thành đang làm cầu nối bằng tay: hỏi bếp định lượng, chép, gõ công thức, tạo mã, đi nhắc. Trong 30 ngày có gần 200 công thức và gần 80 mã hàng do một người tạo tay.

Mục tiêu là một chuỗi số liệu không cần người chép lại: công thức đúng, sản xuất ghi đủ, tồn kho thật, giá vốn đúng, giá thành tháng.

Ba luật:
1. Người làm ra số ghi một lần, tại chỗ. Bếp ghi giấy rồi chụp.
2. Chặn ở cửa nhập, không để sai rồi đi sửa.
3. Máy tự soi mỗi đêm, chỉ đưa lên việc cần người quyết, mỗi việc một người chịu trách nhiệm. Ghi sổ kế toán luôn có người duyệt.

## 2. Hiện trạng đo trên site (chỉ đọc, 23/12)

| Chỗ | Số đo |
|---|---|
| Bánh có bán trong 30 ngày | 168 mã, 55 mã chưa có công thức mặc định (có lẫn hàng mua về bán, bao bì, event, chưa phân loại) |
| Món nước có bán trong 30 ngày | 89 mã, 32 mã chưa có công thức |
| Bánh giữ tồn có bán | 141 mã, 34 mã không có phiếu sản xuất nào trong 30 ngày |
| Bán thành phẩm bánh | 268 trên 291 mã có công thức, chỉ 22 mã có ghi sản xuất trong 30 ngày |
| Công thức mặc định | 593 bản, 39 bản có dòng nguyên liệu giá 0 |

## 3. Bốn chặng

**Chặng 0, tới 31/12.** Không thêm rủi ro mùa Noel. Nạp công thức bếp viết lại (tính cả phần bỏ đi) bằng phiếu Đề xuất công thức đang có. Kiểm món nước tại quầy trước ngày bật trừ nguyên liệu 01/01/2027.

**Chặng 1, công thức.**
- A1. Cổng công thức (mục 4).
- A2. Nạp nhiều trang sổ một lần: mở rộng `doc_so_cong_thuc.py`, vẫn ra phiếu nháp để người duyệt.
- A3. Soát công thức mỗi đêm: món đang bán thiếu công thức, dòng giá 0, mã đã ngừng, mẻ ra bằng tổng nguyên liệu, đơn vị lệch, giá vốn vượt giá bán. Thêm nhóm vào màn Dữ liệu hao hụt và Sức khoẻ hệ thống, không vẽ màn mới.
- A4. Phiếu nhập kho có giá một đơn vị kho lệch nhiều lần so với các lần mua trước thì dừng hỏi. Hiện `gia_khi_nhan.py` chỉ ghi chú, không chặn.
- A5. Lưu vết giá vốn tạm tính mỗi đêm bằng phép tính của `gia_von_tam.py`.

**Chặng 2, sản xuất.**
- B1. Chụp phiếu cân mẻ, sổ lệnh giấy; máy soạn nháp hoàn tất lệnh và mẻ bán thành phẩm; bếp trưởng duyệt rồi mới ghi kho.
- B2. Đối chiếu cuối ngày từng món: làm ra, chuyển, bán, huỷ, tặng, tồn.
- B3. Đủ ba lần cân mẻ thì máy soạn phiếu điều chỉnh công thức.
- B4. Danh sách 10 món đếm mỗi sáng chọn theo rủi ro thay vì lần lượt.

**Chặng 3, giá thành.**
- C1. Màn Giá vốn tạm tính thêm lớp bao bì, hao hụt thật, và (chỉ để xem) công, chi phí chung.
- C2. Gói chốt tháng: định mức so với thực xuất và kiểm kê, tồn dở dang, chứng từ treo, bút toán đề xuất. Kế toán duyệt từng bút toán, máy không tự ghi sổ.
- C3. Báo khi giá nguyên liệu tăng làm món rớt dưới hệ số mục tiêu.

Phép tính tiền, tồn, giá vốn là luật trong mã, không dùng AI. AI chỉ đọc chữ viết tay, gợi ý mã, và luôn có người duyệt sau.

## 4. Cổng công thức: không công thức thì không bán

Anh Việt 23/12/2026: "Chặn bán khi không có công thức cũng ok đó". Hướng đã được chấp thuận; cách chặn dưới đây là đề xuất.

**Chặn ở cửa CHỌN MÓN, không chặn ở cửa GHI NHẬN.** Đơn khách đã đặt hoặc đã trả tiền mà bị chặn lúc lập hoá đơn thì mất đơn, treo tiền và thiếu hoá đơn điện tử, trái luật mọi hoá đơn đều phải xuất. Vì vậy:

| Cửa | Cách xử lý |
|---|---|
| Cấp mã mới (`de_xuat_mon.duyet`, `danh_muc.mo_ma`, Desk) | Món tiệm tự làm mà chưa có phiếu công thức thì vẫn tạo được mã, nhưng ở trạng thái chưa được bán |
| Danh sách món để chọn (quầy, QR tại bàn, web, bánh sỉ, đơn chat, báo giá) | Món chưa đủ công thức bị ẩn hoặc mờ, kèm câu nói rõ thiếu gì và ai làm |
| Máy chủ lúc thêm món vào đơn MỚI | Kiểm lại cùng một hàm, không chỉ ẩn ở giao diện |
| Đơn đã có, đơn đồng bộ từ kênh ngoài, thu tiền, ghi sổ hoá đơn, xuất hoá đơn điện tử, trả hàng | KHÔNG chặn. Cho qua, ghi việc cần xử cho bếp trưởng |

**Một hàm quyết định duy nhất**, ví dụ `cong_ban.duoc_ban(ma)`, trả lời được hay không và lý do. Món phải có công thức khi là món tiệm tự làm. Miễn: hàng mua về bán, bao bì, dịch vụ, phí giao, thẻ, topping lấy thẳng nguyên liệu.

**Thế nào là có công thức:** có bản đang dùng, đã ghi sổ, mặc định, và mọi bán thành phẩm bên trong cũng có công thức. Dòng giá 0 chỉ cảnh báo.

**Bật dần:**
1. Chạy thử: chỉ liệt kê món sẽ bị chặn, không chặn ai.
2. Chỉ chặn mã tạo mới từ ngày bật.
3. Chặn món cũ sau khi danh sách thiếu công thức đã phân loại và về gần 0.

**Van an toàn:** giám đốc hoặc quản lý mở bán tạm một món tới một ngày cụ thể, có lý do, tự hết hạn (nếp của `tat_ban_web.py`).

## 5. Câu hỏi cho Codex

1. Cổng ở mục 4 còn sót cửa bán nào trong mã hiện tại? Có cửa nào mà chặn sẽ làm hỏng đơn đã nhận, đồng bộ, đổi trả hay hoá đơn điện tử?
2. Phân biệt "món tiệm tự làm" với "hàng mua về bán" bằng dữ liệu nào đang có trên Item? Có cần ô mới không?
3. Điều kiện "có công thức" có nên đòi cả bán thành phẩm bên trong? Sửa đổi công thức (huỷ bản cũ, nộp bản mới) có tạo khoảng trống làm món đang bán bị chặn không, và tránh thế nào?
4. B1: từ phiếu giấy tới phiếu kho nháp, điểm nào dễ ghi trùng với lệnh đã hoàn tất trên app? Khoá chống trùng nên là gì?
5. B2: nguồn dữ liệu nào đang có đủ để đối chiếu cuối ngày mà không tính lại ở nơi thứ hai?
6. A4: so giá với mốc nào để bắt sai quy đổi (lệch 5 đến 1.000 lần) mà không chặn nhầm hàng tăng giá theo mùa?
7. Thứ tự bốn chặng có chỗ nào nên đổi? Phần nào thừa, phần nào đã có trong app mà bản này chưa nhận ra?
8. Có cách nào ít thao tác hơn cho bếp và triệt để hơn không?

## 6. Việc này không làm

- Không sửa số quá khứ đã ghi sổ, không chạy bù.
- Không màn mới. Chỗ nào thật sự cần thì hỏi anh Việt trước.
