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
| Bánh có bán trong 30 ngày | 168 mã, 55 mã chưa có công thức mặc định (chưa phân loại: có thể lẫn set, event) |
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
- A4. Phiếu nhập kho có giá một đơn vị kho lệch nhiều lần so với các lần mua trước thì dừng hỏi. Hiện `gia_khi_nhan.py` chỉ ghi chú. Hàng rào tổng tiền theo hoá đơn điện tử (`mua_dich_vu.chan_lech_tong`) không bắt được loại này: sai quy đổi thì tổng tiền vẫn đúng, chỉ số lượng kho và giá một gram sai. Mốc so là trung vị các lần nhập gần nhất của đúng mã, theo đơn vị kho. Lệch từ 3 lần trở lên thì hỏi lại, người nhập xác nhận kèm lý do thì cho qua; lệch ít hơn chỉ ghi chú để không chặn nhầm hàng tăng giá theo mùa. Ngưỡng 3 lần chờ thử trên phiếu nhập cũ trước khi chốt.
- A5. Lưu vết giá vốn tạm tính mỗi đêm bằng phép tính của `gia_von_tam.py`.

**Chặng 2, sản xuất.**
- B1. Chụp phiếu cân mẻ, sổ lệnh giấy; máy soạn **phiếu đề xuất riêng**; bếp trưởng duyệt rồi mới ghi kho.
  - Không lưu nháp thành phiếu kho gắn lệnh: `hoan_tat_phieu()` gọi `_don_phieu_nhap_mo_coi()`, hàm này coi mọi phiếu nháp của lệnh là rác và tháo khỏi lệnh (Codex, #978).
  - Lúc duyệt đi qua đúng cửa hoàn tất đang có: khoá dòng lệnh, đọc lại lượng đã hoàn tất sau khoá, ghi chứng từ và liên kết với phiếu đề xuất trong cùng giao dịch. Lượng trên giấy vượt phần còn lại của lệnh thì dừng hỏi, vì có thể mẻ đó đã bấm trên app.
  - Mỗi tờ in ra mang một số tờ duy nhất kèm mã QR (`giay_bep` hiện chưa có). Khoá chống gửi lại là số tờ cộng số dòng trên tờ, không phải mã lệnh vì một lệnh có thể hoàn tất nhiều đợt, không phải mã ảnh vì chụp lại là ra ảnh khác. Tờ trống không có số thì phải chọn tay và máy cảnh báo khi trùng món, ngày, số lượng.
- B2. Đối chiếu cuối ngày từng món: làm ra, chuyển, bán, huỷ, tặng, tồn.
- B3. Đủ ba lần cân mẻ thì máy soạn phiếu điều chỉnh công thức.
- B4. Đếm hôm nay (`kiem_ke.ds_dem_hom_nay`) đã tự chọn 10 món theo giá trị và món lâu chưa đếm. Chỉ thêm một tiêu chí: món lệch nhiều ở lần đếm trước hoặc ở B2 được lên trước.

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
| Máy chủ lúc nhận một lần bán MỚI với khách (bill tại quầy, thêm món vào bill đang mở, QR, web, sỉ, chat) | Kiểm lại cùng một hàm, không chỉ ẩn ở giao diện |
| Đơn sàn nhập tay (GrabFood, BeFood, GreenSM Food, ShopeeFood), cả lúc chọn món lẫn lúc lưu | KHÔNG chặn. Khách đã mua trên sàn, chỉ là ghi nhận lại. Hiện dòng nhắc thiếu công thức và ghi việc cần xử. Muốn ngừng bán thì tắt món trên sàn |
| Sửa đơn, bill đang mở (`ban_hang.pos_sua_don`, `goi_mon_ban._vao_phieu_tam`) | Chỉ kiểm món thêm mới hoặc phần lượng TĂNG so với dòng máy chủ đã lưu (cộng theo mã, đọc sau khoá). Giữ nguyên, giảm, bỏ món thì luôn qua. Gọi món QR kiểm lúc khách gửi lượt gọi; lượt đã nhận thì quầy đưa vào bill không bị chặn |
| Phần khách đã đặt trong đơn đã có, đơn đồng bộ từ kênh ngoài, thu tiền, ghi sổ hoá đơn, xuất hoá đơn điện tử, trả hàng | KHÔNG chặn. Cho qua, ghi việc cần xử cho bếp trưởng |

**Mới là mới với khách, không phải mới trên máy** (Codex, #978). `ban_hang.tao_don_tay()` vừa phục vụ bán tại quầy vừa nhập lại đơn sàn đã nhận, nên không đặt cổng theo `is_new()` của chứng từ và không chặn chung trong hàm đó. Máy chủ xét theo nguồn đơn đã chuẩn hoá trong danh mục nguồn, không tin cờ do máy khách gửi. Lần gửi lại của một yêu cầu đã nhận cũng không bị chặn.

**Một hàm quyết định duy nhất**, ví dụ `cong_ban.duoc_ban(ma)`, trả lời được hay không và lý do. Món phải có công thức khi là món tiệm tự làm.

**Nhận ra món tiệm tự làm:** mặc định mọi mã bánh và nước bán ra đều phải có công thức, trừ mã được đánh dấu miễn.
- Số đo 23/12: 87 mã bánh và nước có bán trong 30 ngày mà chưa có công thức, không mã nào từng có dòng nhập kho hay hoá đơn mua đã ghi sổ. Nghĩa là trong nhóm này chưa thấy hàng mua về bán.
- Cờ được mua (`is_purchase_item`) không dùng làm dấu miễn được: 102 mã đang có công thức cũng bật cờ này.
- Ô Bếp phụ trách để trống cũng không miễn được, vì `_bep_cua_mon` leo tiếp lên nhóm hàng (Codex, #978).
- Dấu miễn: thêm một lựa chọn "Không qua bếp" vào chính ô Bếp phụ trách trên món, không thêm ô mới. Phép suy bếp ở máy chủ và ở app phải dừng tại lựa chọn này trước khi leo nhóm. Người có quyền danh mục đặt, có lưu vết.
- Bao bì, dịch vụ, phí giao, thẻ miễn theo loại hàng của `danh_muc.LOAI_HANG`.

**Thế nào là có công thức:** có bản đang dùng, đã ghi sổ, mặc định, và mọi bán thành phẩm bên trong cũng có công thức. Dòng giá 0 chỉ cảnh báo. Sửa công thức trên app không tạo khoảng trống vì `cong_thuc.ghi_so` đổi bản mặc định trong cùng một yêu cầu. Huỷ công thức trên Desk rồi mới nộp bản mới thì có khoảng trống: món đã từng có công thức được bán tiếp 24 giờ và báo bếp trưởng.

**Bật dần:**
1. Chạy thử: chỉ liệt kê món sẽ bị chặn, không chặn ai.
2. Chỉ chặn mã tạo mới từ ngày bật.
3. Chặn món cũ sau khi danh sách thiếu công thức đã phân loại và về gần 0.

**Van an toàn:** giám đốc hoặc quản lý mở bán tạm một món tới một ngày cụ thể, có lý do, tự hết hạn (nếp của `tat_ban_web.py`).

## 5. Đã trả lời và còn mở

| Câu | Trả lời |
|---|---|
| Cổng còn sót cửa nào | Đơn sàn nhập tay, đã thêm ở mục 4 (Codex) |
| Thêm món vào đơn đang mở | Kiểm phần tăng thêm, không miễn cả đơn (Codex) |
| Phân biệt món tự làm | Mọi mã bánh, nước đều cần, trừ mã đặt "Không qua bếp" ở ô Bếp phụ trách (Codex) |
| Khoảng trống khi sửa công thức | App không có, Desk có, cho 24 giờ |
| Khoá chống trùng giấy và app | Số tờ cộng dòng, duyệt qua cửa hoàn tất, khoá theo lệnh (Codex) |
| Phần đã có trong app | Đếm 10 món đã chọn theo giá trị, B4 thu gọn |
| Ngưỡng giá nhập | Đề xuất 3 lần, thử trên phiếu cũ trước khi chốt |

Nguồn số cho đối chiếu cuối ngày (B2), chia theo cách món được trừ kho (Codex):
- **Món giữ tồn:** đọc sổ kho theo món và kho, phân theo loại chứng từ. Bill chưa trừ kho tách một dòng riêng để không báo lệch giả.
- **Món không giữ tồn (nước):** sổ kho chỉ có nguyên liệu, vì phiếu xuất ghi mã nguyên liệu. Lượng bán lấy từ dòng hoá đơn, nối với phiếu xuất nguyên liệu qua `vgb_hd_tru_bu`. Không có số làm ra để so, nên chỉ kiểm bill nào chưa có phiếu xuất, không tính lại định mức.

## 6. Việc này không làm

- Không sửa số quá khứ đã ghi sổ, không chạy bù.
- Không màn mới. Chỗ nào thật sự cần thì hỏi anh Việt trước.
