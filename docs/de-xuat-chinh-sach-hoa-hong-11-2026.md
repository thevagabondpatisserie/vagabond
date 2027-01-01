# Đề xuất chính sách hoa hồng và thưởng toàn tiệm, máy tự tính

Bản 2, 27/11/2026, sửa ngày 28/11 theo 3 góp ý Codex trên #628. Chưa có code. Bản 1 (17/11) nằm ở PR #582, Codex đã rà và chỉ ra 10 điểm; PR đó đã đóng vì nhánh quá cũ, bản này dựng lại trên main. Bàn ở issue #583.

Repo này công khai nên tài liệu không ghi tên người, không ghi lương từng người. Số trong ví dụ là số tròn.

## 1. Tóm tắt cho anh Việt

- **Vấn đề:** hiện chỉ 3 vị trí có hoa hồng (Sales, Quản lý cửa hàng, Marketing), phần lớn là phiếu tự khai: người nhận tự tính bằng Excel, kế toán tính lại tay. Sales và Marketing dùng hai con số doanh thu bánh ổ khác nhau cho cùng một tháng.
- **Việc sẽ làm:** một chính sách cho mọi bộ phận, một nguồn số liệu. Ngày 1 hằng tháng máy tự dựng phiếu KPI cho từng người, đi theo đường duyệt 5 bước đang có. Cuối quý máy tính lại phần của Sales và Marketing trên tổng quý.
- **Kết quả sẽ thấy:** mỗi người mở app thấy số của mình đang chạy trong tháng, kèm từng dòng tính. Kế toán chỉ soát ngoại lệ.
- **Anh đã chốt:** mốc 600 triệu cho Marketing, trần 6 triệu/người/tháng, thưởng mùa vụ riêng, ngày ghi sổ hoá đơn, giờ công theo bảng chấm công Phòng Nhân sự (17/11). Ngày 27/11 anh đồng ý 4 điểm mới: quyết toán theo quý, tại bàn tính 10% phần gọi thêm đã trả tiền, mức chuẩn cho bộ phận hỗ trợ, thẻ "D1" trên Pancake.
- **Anh chốt tối 28/11:** foodapp giảm trơn (Q6); luật làm không trọn quý (Q7). Người phụ trách và nhóm thưởng anh tự chọn trong Cài đặt nhân sự.
- **Anh chốt thêm 28/11:** người phụ trách quầy và bếp có thưởng phụ trách, tự cài (Q8, mục 3.10).
- **Anh định hướng 28/11:** thưởng phụ trách không quá khoảng 1,5 triệu một tháng.
- **Anh chốt 03/12:** đồng ý chính sách bản 2. Mọi mức của chính sách phải nằm trong Cài đặt để tự sửa sau này (mục 7.1).
- **Còn chờ anh:** đặt con số cụ thể cho từng điểm và bếp khi có màn Cài đặt.

## 2. Bốn nguyên tắc

1. **Trả cho phần làm thêm được**, không trả cho doanh thu vốn đã có.
2. **Không có bậc nhảy, không lợi khi dời đơn.** Tỷ lệ tăng giảm trơn. Mốc tính theo tháng để chi tạm, quyết toán trên tổng quý (mục 3.0). Bảng bậc hiện tại trong `kpi.CAU_HINH_MAC_DINH` có bậc nhảy ở mốc 600 triệu, sẽ thay.
3. **Một trần cho khoản thường, một trần cho mùa vụ.** Mục 3.7.
4. **Luật mới áp từ kỳ sau** (kỳ của Sales và Marketing là quý, của bộ phận khác là tháng; mục 7.1)**.** Không sửa phiếu, bảng lương, hoá đơn của kỳ đã chi. Chênh lệch chi bổ sung hoặc trừ ở kỳ sau, có dòng ghi rõ (mục 5, F2).

## 3. Chính sách theo bộ phận

### 3.0 Quyết toán theo quý (Sales và Marketing)

- Mỗi tháng máy tính theo công thức tháng và **chi tạm**.
- Tháng cuối quý máy tính lại công thức trên **tổng doanh thu quý**: mốc quý bằng 3 lần mốc tháng (1,8 tỷ), trần quý bằng 3 lần trần tháng (18 triệu). Phiếu tháng cuối quý = số đúng của quý trừ tổng đã chi tạm hai tháng trước. Âm thì là khoản trừ, đi theo F2 (không trừ lương cứng).
- Marketing: tỷ lệ r của quý tính trên tỷ lệ chi phí quảng cáo cả quý.
- Ví dụ: hai cách bán ra cùng tổng quý 1,9 tỷ.

| | Bán đều 600, 600, 700 | Dời 50 triệu: 650, 550, 700 |
|---|---|---|
| Tạm chi tháng 1, 2, 3 | 0; 0; 3,0 tr | 1,5 tr; 0; 3,0 tr |
| Cộng tạm chi | 3,0 tr | 4,5 tr |
| Đúng theo quý: 3% x (1,9 tỷ trừ 1,8 tỷ) | 3,0 tr | 3,0 tr |
| Phiếu tháng 3 | 3,0 tr | 1,5 tr |

- Quý đầu tiên áp: tháng 1 đến 3/2027. Tháng 12/2026 chạy theo tháng như cũ.
- **Làm không trọn quý** (vào làm, nghỉ việc, hoặc đổi bộ phận giữa quý): quyết toán trên đúng những ngày người đó giữ vai này.
  - Doanh thu tính: hoá đơn ghi sổ từ ngày bắt đầu tới ngày kết thúc giữ vai trong quý, kể cả tháng làm dở.
  - Mốc và trần tính theo tỷ lệ ngày: mốc quý 1,8 tỷ x số ngày giữ vai / số ngày của quý. Trần làm tương tự.
  - Người nghỉ việc được quyết toán ngay ở phiếu tháng nghỉ, không chờ hết quý.
  - Ví dụ: nghỉ ngày 15/2 trong quý 1/2027 (90 ngày). Ngày giữ vai 1/1 tới 15/2 là 46 ngày. Mốc = 1,8 tỷ x 46/90 = 920 triệu. Doanh thu 1/1 tới 15/2 là 1.000 triệu thì phần quý = 3% x 80 triệu = 2,4 triệu.
  - Tạm chi tháng làm dở cũng dùng mốc tháng theo tỷ lệ ngày, để tháng nghỉ không bị mốc cả tháng.
  - Tạm chi đã nhận ít hơn số quyết toán thì chi bổ sung ở phiếu tháng kết thúc vai.
  - Tạm chi đã nhận nhiều hơn số quyết toán:
    - **nghỉ việc:** không đòi lại (F6);
    - **đổi bộ phận hoặc vào làm giữa quý, vẫn làm ở tiệm:** phần thừa là khoản trừ, đi theo F2d (trừ vào hoa hồng các kỳ sau, không trừ lương cứng, sau 3 kỳ giám đốc duyệt xoá).
  - Ví dụ đổi bộ phận: làm Sales tới 15/2, tháng 1 đã tạm chi 6 triệu, quyết toán tới 15/2 được 2,4 triệu thì phần thừa 3,6 triệu được trừ dần vào hoa hồng ở bộ phận mới.
- **Chạy lại quyết toán quý:** phiếu tháng cuối quý luôn tính lại từ đầu (số đúng của quý trừ tổng đã chi tạm), thay số cũ chứ không cộng thêm. Bấm tính hai lần ra cùng một số.

### 3.1 Sales (đặt bánh online)

- Hoa hồng tháng = 3% x (doanh thu bánh ổ online trừ 600 triệu). Không âm. Quyết toán quý theo 3.0.
- Bánh ổ online = dòng hàng nhóm "Bánh ổ sinh nhật" trên hoá đơn đơn Pancake đã ghi sổ, trừ hàng tặng, trừ đơn của D1 (mục 3.8).
- Bán kèm: 5% trên phần món bán kèm trong đơn có bánh ổ (bánh nướng, hộp quà, nến, phụ kiện). Không tính phí giao.
- Mùa vụ: 0,3% doanh thu nhóm bánh theo mùa (Trung thu, Giáng sinh, Tết). Tính riêng, có trần riêng (3.7), nên tháng 12 vẫn có phần mùa vụ dù bánh ổ không qua mốc.

### 3.2 Marketing

- Hoa hồng bánh ổ = r x (doanh thu bánh ổ toàn bộ, cả online và D1, trừ 600 triệu). Không âm. Quyết toán quý theo 3.0.
- r theo tỷ lệ chi phí quảng cáo trên doanh thu bánh ổ: từ 10% trở xuống r = 1,5%; từ 10% đến 15% giảm đều về 0,75%; trên 15% r = 0,75%.
- **Chi phí quảng cáo tính theo ngày quảng cáo chạy thật** (báo cáo theo ngày của nền tảng), không theo ngày xuất hoá đơn hay ngày nạp tiền. Dời ngày thanh toán không đổi được r.
- **Chi phí dùng chung phải chia trước.** Chiến dịch chạy cho cả bánh ổ và bánh mùa vụ thì ghi tỷ lệ chia lúc tạo chiến dịch; không sửa tỷ lệ sau khi chiến dịch đã chạy. Chiến dịch không ghi tỷ lệ thì tính cả vào bánh ổ.
- Chi quảng cáo trên 100 triệu/tháng phải xin giám đốc duyệt trước, kèm ngân sách và mục tiêu. **Đã duyệt vẫn tính vào tỷ lệ chi phí.** Bản 1 có ngoại lệ "khoản đã duyệt không làm giảm r", bỏ vì nó thưởng cho việc xin loại chi phí ra khỏi phép tính.
- Foodapp **giảm trơn** (anh chốt 28/11, thay bảng bậc 1%, 0,6%, 0,3%, 0): tỷ lệ theo chi phí khuyến mãi app trên doanh thu app.
  - Từ 15% trở xuống: 1%.
  - Từ 15% tới 21%: giảm đều về 0.
  - Trên 21%: 0.
  - Giữ hai điều kiện: huỷ đơn từ 3% trở xuống, điểm đánh giá từ 4,7.
  - Ví dụ doanh thu app 450 triệu: chi phí 15,1% được 4,4 triệu (bảng bậc chỉ 2,7 triệu); chi phí 18,1% được 2,2 triệu (bảng bậc 1,35 triệu); chi phí 20% được 0,75 triệu (bảng bậc 1,35 triệu).
- Mùa vụ 0,3% như Sales.

### 3.3 Quản lý cửa hàng

- 5% doanh thu đơn bánh ổ của D1 (đơn có thẻ "D1", mục 3.8), cộng 1% phần doanh thu Shopee vượt chỉ tiêu tháng.

### 3.4 Nhân viên quầy và bar

**Mã giới thiệu đơn bánh ổ D1:** nhân viên nhập số điện thoại của mình vào ô Mã giới thiệu, nhận 2% tiền hàng. Đã có (`gioi_thieu.py`).

**Thưởng gọi thêm tại bàn (đổi so với bản 1, anh chốt 27/11):**
- Thưởng = **10% tiền hàng của các lượt gọi thêm** (lượt thứ hai trở đi trên cùng bill), **chỉ phần khách đã trả tiền**. Không còn 2% cả bill. Bàn chỉ gọi một lượt thì 0.
- Lượt gọi thêm được tính khi gửi sau lượt trước ít nhất 15 phút. Mỗi bill tối đa 20.000 đ.
- Người nhận: người có số điện thoại ở lượt gọi thêm đó. Lượt không có số thì không ai nhận phần của lượt đó.
- Món quầy bỏ khỏi bill (khách không nhận, không trả) thì không tính. Nhờ vậy nhân viên tự cầm máy quét QR gọi món cũng không ra tiền nếu khách không trả.
- Ví dụ: bàn gọi 300.000 đ, nhân viên mời thêm một Canelé 65.000 đ, khách trả đủ. Bản 1: 2% x 365.000 = 7.300 đ. Bản 2: 10% x 65.000 = 6.500 đ.

**Quỹ đội quầy và bar (đổi so với bản 1):**
- Quỹ tháng của mỗi điểm = 5% x (doanh thu tại chỗ của điểm trong tháng trừ mức nền tháng của điểm). Không âm. Trần 8 triệu/điểm/tháng.
- Doanh thu tại chỗ = hoá đơn đã ghi sổ nguồn Tại chỗ, QR tại bàn, Mang về của điểm, trừ hàng tặng, nội bộ, giảm giá.
- Mức nền ban đầu = bình quân doanh thu tại chỗ tháng 9 đến 11/2026 của điểm. Giám đốc đặt lại mỗi quý, nâng theo đúng mức tăng giá bán. Đổi mức nền áp từ quý sau.
- Gộp hay tách bill không đổi doanh thu, nên không đổi quỹ. Bản 1 tính theo bill bình quân nhân số bill: gộp hai bàn thành một bill làm quỹ tăng, đã bỏ.
- **Huỷ và hoàn tiền giảm quỹ dần, không còn vách 3%:** hệ số quỹ = 1 khi tỷ lệ huỷ hoàn từ 2% trở xuống, giảm đều về 0 ở 6%. Ví dụ 3,2% thì nhận 70% quỹ. Tỷ lệ = tiền hàng huỷ và hoàn trên tổng tiền hàng tại chỗ của điểm đó trong tháng, theo ngày ghi sổ.
- Chia theo giờ công (F11).
- Người phụ trách quầy của điểm (chọn trong Cài đặt nhân sự) là người duyệt mặc định của điểm, không có khoản thưởng riêng ngoài phần chia quỹ theo giờ công. Khoản riêng của người phụ trách theo mục 3.10.

**Món chỉ định:** mỗi tháng giám đốc chọn 3 đến 5 món, 3.000 đến 5.000 đ mỗi phần bán ra, ghi theo người bán trên bill.

### 3.5 Bếp

- Quỹ bếp = 0,5% x (doanh thu bánh ổ cộng bánh theo mùa) x hệ số chất lượng.
- Hệ số 1 khi hàng lỗi phải làm lại từ 2% trở xuống VÀ hao hụt trong định mức; 0,5 khi trượt một điều; 0 khi trượt cả hai.
- Bếp trưởng chia theo giờ công. Người phụ trách bếp là người duyệt yêu cầu của bếp, thưởng phụ trách theo mục 3.10.

### 3.6 Kế toán, Thu mua, Thiết kế, Chụp ảnh, Giao hàng (anh chốt 27/11)

- Thưởng hiệu quả = **mức chuẩn** x hệ số xếp loại (`kpi.XEP_LOAI`). Mức chuẩn: nhân viên 1 triệu, người phụ trách 1,5 triệu. Đây là mức chuẩn, không phải trần: xuất sắc được nhiều hơn.

| Xếp loại (điểm) | Hệ số | Nhân viên | Người phụ trách |
|---|---|---|---|
| Xuất sắc (từ 100) | 1,25 | 1.250.000 | 1.875.000 |
| Tốt (85 đến 99) | 1,10 | 1.100.000 | 1.650.000 |
| Đạt (70 đến 84) | 1,00 | 1.000.000 | 1.500.000 |
| Chưa đạt (dưới 70) | 0 | 0 | 0 |

- Người vào giữa tháng tính theo số ngày công. Chi qua khoản "Hiệu quả công việc" có sẵn trong quy chế lương thưởng.
- Tiêu chí ưu tiên cái máy đo được:

| Bộ phận | Máy đo | Quản lý chấm |
|---|---|---|
| Kế toán | Đơn treo cuối kỳ, hoá đơn điện tử xuất đủ đúng hạn, giao dịch ngân hàng chưa khớp | Hồ sơ đủ, tiết kiệm chi phí |
| Thu mua | Phiếu nhận thiếu, giá nhập so bảng giá, đơn trên 10 triệu có 3 báo giá | Không để hết nguyên liệu chính |
| Thiết kế | Món đang bán thiếu ảnh hoặc ấn phẩm trên web | Đúng hạn, đúng nhận diện, số lần sửa |
| Chụp ảnh | Món mới có ảnh trước ngày mở bán | Ảnh dùng được, bộ ảnh mùa vụ đúng lịch |
| Giao hàng | Đơn giao đúng giờ, đơn hỏng, thu tiền đủ | Thái độ, phối hợp |

### 3.7 Thứ tự áp trần (đổi so với bản 1)

1. Tính từng khoản thường của người đó: hoa hồng bánh ổ, foodapp, bán kèm, mã giới thiệu đơn D1, thưởng gọi thêm tại bàn, món chỉ định, phần chia quỹ đội.
2. **Cộng tất cả khoản thường rồi mới chặn ở 6 triệu/tháng** (18 triệu/quý khi quyết toán quý). Hiện phiếu cộng tiền giới thiệu ngoài trần; sẽ đưa vào trong trần.
3. Thưởng mùa vụ tính riêng, **trần 4 triệu/người/mùa** (một mùa có thể trải qua hai tháng, trần tính trên cả mùa).
4. Thưởng hiệu quả bộ phận hỗ trợ (3.6) không thuộc hai trần trên.
5. Phần bị chặn ghi vào sổ vượt trần của người đó để minh bạch. Không tự chi bổ sung; giám đốc có thể duyệt chi thưởng riêng.

### 3.8 Tách đơn D1 (anh chốt 27/11)

- Mã giới thiệu cho biết **ai được thưởng**, không cho biết **nơi nào nhận đơn**. Bản 1 dùng mã giới thiệu làm dấu tách duy nhất, có hai lỗi: nhân viên D1 quên nhập số thì đơn D1 tính cho Sales; khách đặt online dùng số nhân viên D1 thì đơn bị trừ khỏi Sales oan.
- Dấu nơi nhận đơn: **thẻ "D1" trên đơn Pancake**, nhân viên D1 gắn khi tạo đơn bánh ổ ở quầy.
- Máy xếp mỗi đơn bánh ổ Pancake đã ghi sổ:
  - Có thẻ "D1": đơn của D1. Quản lý cửa hàng 5%, nhân viên có số ở Mã giới thiệu 2%. Không vào doanh thu của Sales.
  - Không có thẻ nhưng có dấu hiệu D1 (số nhân viên D1 ở Mã giới thiệu, hoặc tài khoản Pancake của nhân viên D1 tạo đơn): **chờ đối soát**. Không cộng cho ai. Quản lý cửa hàng và Sales xác nhận trong 5 ngày đầu tháng sau; quá hạn thì giám đốc chốt.
  - Không thẻ, không dấu hiệu D1: đơn online, tính cho Sales.
- Marketing tính trên cả hai nhóm nên không bị ảnh hưởng bởi việc xếp.

### 3.9 Ghép bộ phận iPOS HRM sang bộ phận hoa hồng

Lấy từ danh sách nhân viên đang làm trên iPOS HRM ngày 28/11/2026 (62 tài khoản, 61 người). Chỉ ghi số người; danh sách tên giữ ngoài repo.

| Bộ phận trên iPOS | Số người | Bộ phận hoa hồng | Ghi chú |
|---|---|---|---|
| SERVER, CASHIER, BARISTA | 16 | Quầy và bar (3.4), theo điểm làm | Quỹ đội chia theo điểm; người có vai quản lý điểm trên iPOS là ứng viên người phụ trách |
| KITCHEN PASTRY | 22 | Bếp (3.5) | Bếp trưởng chia quỹ theo giờ công |
| ACCOUNTING | 5 | Kế toán (3.6) | |
| Purchasing | 1 | Thu mua (3.6) | |
| MARKETING | 3 | Marketing (3.2) hoặc Thiết kế, Chụp ảnh (3.6) | Cần anh chỉ ai hưởng 3.2, ai hưởng 3.6 |
| SHIPPER | 2 | Giao hàng (3.6) | |
| KD | 1 | Quản lý cửa hàng (3.3) | |
| ADMIN | 9 | Tách từng người | Gồm chủ, quản lý điểm, Sales (3.1) và nhân viên văn phòng; cần anh chỉ từng người |
| STEWARDING, SERCURITY | 2 | Chưa có trong chính sách | Cần anh chọn: đưa vào 3.6 hay không |

Một tài khoản chung "Quản lý nhân sự" trên iPOS không phải người, bỏ qua.

### 3.10 Thưởng phụ trách quầy và bếp (anh chốt 28/11)

Người phụ trách quầy của từng điểm và người phụ trách bếp có thêm thưởng phụ trách. Kiểu và mức đặt trong Cài đặt nhân sự, riêng cho từng điểm và cho bếp:

| Kiểu | Cách tính | Ai chịu |
|---|---|---|
| Không có (mặc định cho tới khi anh đặt) | Chỉ nhận phần chia theo giờ công | |
| Hệ số phần chia quỹ | Giờ công của người phụ trách nhân hệ số khi chia quỹ, ví dụ 1,5 | Tổng quỹ không đổi; những người còn lại nhận ít đi một chút |
| Mức cố định mỗi tháng | Cộng thêm một số tiền cố định | Công ty chi thêm ngoài quỹ |

- Ví dụ hệ số 1,5: quỹ 4 triệu, 5 người cùng 160 giờ. Không hệ số mỗi người 800.000 đ. Có hệ số: người phụ trách tính 240 giờ, nhận 1.091.000 đ; bốn người còn lại mỗi người 727.000 đ.
- Mức cố định chỉ chi khi tháng đó bộ phận có quỹ lớn hơn 0 và người phụ trách đạt xếp loại từ Đạt, để không thành lương cứng trá hình. Điều kiện này cũng là ô cài đặt (bật mặc định).
- Thưởng phụ trách là khoản thường: cộng vào rồi mới chặn trần 6 triệu (3.7).
- Anh định hướng tối 28/11: mức khoảng 1,5 triệu đồng một tháng trở lại. Ô nhập vì vậy chặn trần 1.500.000 đ một người một tháng cho kiểu Mức cố định; với kiểu Hệ số, phần nhận thêm so với chia đều cũng không vượt trần này. Trần là ô cài đặt, chỉ giám đốc sửa.
- Đổi kiểu hoặc mức áp từ kỳ sau. Đổi người phụ trách giữa tháng thì tính theo số ngày giữ vai.

## 4. Số liệu nền (làm tròn)

- Doanh thu toàn tiệm tháng thường khoảng 2 tỷ: đơn online khoảng 1,1 tỷ, tại quầy khoảng 0,5 tỷ, app giao hàng khoảng 0,45 tỷ.
- Đơn online có hai đỉnh: Trung thu (tháng 9) và Giáng sinh (tháng 12). Tháng 12/2025 gần một nửa doanh thu online là bánh theo mùa, bánh ổ sinh nhật lại thấp hơn tháng thường. Vì vậy cần thưởng mùa vụ riêng.
- Thưởng hiện chiếm khoảng 21% đến 24% tổng thu nhập của 3 vị trí đang có hoa hồng. Chính sách mới giữ mặt bằng này.
- Chi phí dự kiến khoảng 24 triệu tháng thường, 30 triệu tháng 12, tức khoảng 1,1% đến 1,2% doanh thu.

## 5. Luật công bằng và chống lách

| # | Tình huống | Luật |
|---|---|---|
| F1 | Đơn ghi sổ tháng này, giao tháng sau | Tính theo ngày ghi sổ hoá đơn (anh chốt 17/11) |
| F2 | Đơn huỷ hoặc hoàn tiền SAU khi đã chi | Xem F2a đến F2d dưới bảng |
| F3 | Khách đặt bằng chính số của người giới thiệu | Không tính. Đã có (`tu_gioi_thieu`) |
| F4 | Hai nhân viên cùng phục vụ một bàn | Mỗi lượt gọi thêm một người, theo số ở lượt đó. Chỉ quản lý đổi người, có lý do và vết (`doi_nguoi` đã có) |
| F5 | Dời đơn qua tháng để ăn mốc | Quyết toán quý (3.0) |
| F6 | Nhân viên nghỉ việc | Nhận phần đã ghi sổ tới ngày nghỉ, quyết toán ngay ở phiếu tháng nghỉ theo luật "làm không trọn quý" (3.0). Không đòi lại tạm chi và khoản hoàn về sau |
| F7 | Nhân viên mới, thử việc | Có hoa hồng như nhân viên chính thức. Thưởng hiệu quả tính theo ngày công |
| F8 | Hàng tặng, nội bộ, khách sỉ, hợp đồng B2B | Không vào doanh thu tính hoa hồng |
| F9 | Doanh thu có VAT hay chưa | Mốc đặt theo giá có VAT. Máy đọc giá trị có VAT, trừ giảm giá, trừ phí giao |
| F10 | Giảm giá, điểm thành viên, ưu đãi | Trừ khỏi doanh thu tính hoa hồng (`tien_tinh` đã làm vậy) |
| F11 | Chia quỹ theo giờ công | Giờ công lấy từ bảng chấm công Phòng Nhân sự gửi mỗi tháng (anh chốt 17/11) |
| F12 | Một người thuộc hai bộ phận | Mỗi người một phiếu một kỳ. Ghi theo bộ phận chính, dòng phụ cộng vào, chung trần |
| F13 | Minh bạch | Mỗi người xem số của mình đang chạy. Có 5 ngày sau kỳ gửi ý kiến trước khi kế toán soát |
| F14 | Cài đặt sai | Chặn ở ô cài đặt. Đổi cài đặt áp từ kỳ sau: mức của Sales, Marketing và mức nền quỹ đội từ quý sau, mức khác từ tháng sau (mục 7.1) |
| F15 | Tách sẵn giỏ thành hai lượt tại bàn | Lượt sau phải cách 15 phút, tối đa 20.000 đ/bill, chỉ tính phần đã trả |
| F16 | Gộp hoặc tách bill để đổi quỹ đội | Quỹ theo doanh thu, không theo số bill (3.4) |

**F2, thu hồi khi huỷ hoặc hoàn tiền:**
- F2a. Ba trạng thái tách bạch: phiếu **đã duyệt**, **đã cộng vào lương** của một tháng (anh chốt 01/01/2027: thưởng và hoa hồng trả cùng lương, không qua luồng chi), **đã chi** (tháng lương đó đã chốt và gửi Phòng Nhân sự). Đơn hoàn trước khi phiếu đã chi thì tính lại phiếu, không thu hồi.
- F2b. Sau khi đã chi: thu hồi đúng người **đã nhận tiền** của đơn đó, đọc từ dòng phiếu đã chi, không đọc người giới thiệu hiện tại trên hoá đơn (quản lý có thể đã đổi người sau đó).
- F2c. Mỗi **chứng từ hoàn** xử lý đúng một lần, khoá theo mã chứng từ hoàn (không khoá theo mã đơn). Một đơn hoàn một phần nhiều lần thì mỗi lần hoàn là một dòng thu hồi riêng.
  - Tiền thu hồi lần đó = hoa hồng đã chi của đơn x tiền hoàn lần đó / tiền tính hoa hồng của đơn.
  - Sổ thu hồi giữ tổng tiền hoàn luỹ kế của đơn. Tổng thu hồi của một đơn không bao giờ vượt hoa hồng đã chi cho đơn đó.
  - Ví dụ: đơn 1.000.000 đ, đã chi 30.000 đ. Hoàn 200.000 đ rồi hoàn thêm 300.000 đ thì thu 6.000 đ rồi 9.000 đ. Xử lý lại chứng từ hoàn thứ nhất thì không thu thêm.
- F2d. Trừ vào hoa hồng các kỳ sau của người đó, không trừ lương cứng, không trừ âm quá số được nhận kỳ đó. Sau 3 kỳ chưa trừ hết thì giám đốc duyệt xoá phần còn lại.

## 6. Dữ liệu máy cần, đã có hay chưa

| Dữ liệu | Có chưa | Ghi chú |
|---|---|---|
| Dòng hàng theo nhóm món trên hoá đơn đã ghi sổ | Có | Nhóm "Bánh ổ sinh nhật", "Hộp bánh theo mùa" |
| Nguồn đơn (Pancake, Tại chỗ, QR tại bàn, app) | Có | `custom_nguon` |
| Hàng tặng, huỷ, hoàn tiền | Có | `vgb_qua_tang`, `vgb_huy`, phiếu hoàn |
| Người giới thiệu và loại đơn | Có | `vgb_nguoi_gioi_thieu`, `vgb_gt_loai` |
| Lượt gọi của một bàn, giờ gửi, tiền từng lượt | Có, cần đọc | Doctype `Vagabond Goi Mon Ban`, lượt sau cộng vào cùng bill |
| Thẻ "D1" và người tạo đơn trên Pancake | Chưa | Cần tạo thẻ trên Pancake và đồng bộ thẻ, người tạo vào hoá đơn |
| Người bán trên bill quầy | Có ô, ít dùng | `vgb_nguoi_ban`. Khoảng 80% bill một điểm đang chung một tài khoản |
| Chi phí quảng cáo theo ngày chạy | Chưa | Nối Meta Ads (anh tự tạo mã truy cập) hoặc nhập tay kèm báo cáo |
| Giảm giá, huỷ, điểm đánh giá của app | Chưa | Nạp báo cáo cửa hàng của app mỗi tháng |
| Giờ công | Chưa | Nạp bảng chấm công Phòng Nhân sự gửi mỗi tháng |
| Hàng lỗi, hao hụt bếp | Một phần | Phiếu huỷ hàng có; định mức hao hụt trên công thức |
| Trạng thái "đã chi" của phiếu | Chưa | Kế toán đánh dấu khi Phòng Nhân sự đã trả |

## 7. Phạm vi kỹ thuật dự kiến cho PR sau

- Cài đặt chính sách trong nhóm Hoa hồng và thưởng của ô Cài đặt nhân sự, có ngày hiệu lực (mục 7.1).
- Hàm THUẦN cho từng công thức, ca kiểm cho từng luật ở mục 3 và 5: quyết toán quý, trần gộp, hệ số huỷ hoàn, xếp đơn D1, lượt gọi thêm, sổ thu hồi.
- Mỗi tháng máy dựng phiếu cho từng người. Phiếu tự khai giữ làm đường dự phòng.
- Sổ thu hồi và sổ vượt trần theo người.
- Bảng xuất cho Phòng Nhân sự lấy từ phiếu đã duyệt.
- Phiếu hoa hồng của tôi: mỗi người xem số đang chạy trong tháng kèm từng dòng tính (anh chốt 03/12).

### 7.1 Mức nào cũng sửa được trong Cài đặt (anh chốt 03/12)

Không con số nào của chính sách nằm cứng trong mã. Giá trị ban đầu lấy đúng các mức ở mục 3.

| Nhóm | Ô cài đặt (giá trị ban đầu) | Mục |
|---|---|---|
| Chung | Trần khoản thường mỗi người mỗi tháng (6 triệu) và mỗi quý (18 triệu); trần mùa vụ mỗi người mỗi mùa (4 triệu); kỳ quyết toán của Sales và Marketing (quý) | 3.0, 3.7 |
| Sales | Tỷ lệ bánh ổ online (3%); mốc trừ (600 triệu); bán kèm (5%); mùa vụ (0,3%) | 3.1 |
| Marketing | Mốc trừ (600 triệu); r theo chi phí quảng cáo (1,5% tới 10%, giảm đều về 0,75% ở 15%); ngưỡng chi phải xin duyệt (100 triệu); foodapp (1% tới 15%, về 0 ở 21%; huỷ đơn tới 3%, điểm đánh giá từ 4,7); mùa vụ (0,3%) | 3.2 |
| Quản lý cửa hàng | Đơn bánh ổ D1 (5%); phần Shopee vượt chỉ tiêu (1%) và chỉ tiêu Shopee tháng | 3.3 |
| Quầy và bar | Mã giới thiệu đơn D1 (2%); gọi thêm tại bàn (10%, lượt cách 15 phút, tối đa 20.000 đ mỗi bill); quỹ đội (5%, trần 8 triệu mỗi điểm, mức nền từng điểm); hệ số huỷ hoàn (1 tới 2%, về 0 ở 6%); món chỉ định và mức mỗi phần | 3.4 |
| Bếp | Quỹ bếp (0,5%); ngưỡng hàng lỗi (2%); hệ số chất lượng (1, 0,5, 0) | 3.5 |
| Bộ phận hỗ trợ | Mức chuẩn nhân viên (1 triệu) và người phụ trách (1,5 triệu); hệ số theo xếp loại (1,25, 1,10, 1,00, 0) | 3.6 |
| Thưởng phụ trách | Kiểu (không có, hệ số phần chia quỹ, mức cố định) và mức, theo từng điểm và bếp | 3.10 |
| Đơn D1 | Tên thẻ trên Pancake ("D1"); số ngày chờ đối soát (5) | 3.8 |
| Người và bộ phận | Ai thuộc bộ phận hoa hồng nào, người phụ trách, nhóm thưởng | 3.9 |

Luật cho cài đặt:
- Chỉ giám đốc và Kế toán sửa; mỗi lần sửa ghi người sửa, giờ sửa, giá trị cũ và mới.
- Mỗi lần sửa có **ngày hiệu lực**, và ngày đó chỉ được là ngày đầu một kỳ (anh Việt chốt 03/12, trả lời góp ý Codex trên 2da00ef):
  - Mức của **Sales và Marketing** (nhóm Sales, Marketing, và trần khoản thường khi áp cho người quyết toán quý): chỉ đổi từ **ngày đầu quý sau**. Sửa trong tháng 1 thì sớm nhất có hiệu lực từ 01/04. Nhờ vậy mỗi quý chỉ có đúng một bản cài đặt: tạm chi ba tháng và quyết toán quý cùng tính theo bản đó, không có chuyện mức cuối quý đổi ngược số của tháng đầu quý.
  - Mức của các nhóm còn lại (Quản lý cửa hàng, Quầy và bar, Bếp, Bộ phận hỗ trợ, Thưởng phụ trách, Đơn D1): đổi từ **ngày đầu tháng sau**. Riêng mức nền quỹ đội vẫn theo 3.4: đặt lại mỗi quý, áp từ quý sau.
  - Hệ thống không cho lưu ngày hiệu lực rơi vào giữa kỳ, hay rơi vào kỳ đang chạy hoặc đã chốt; màn Cài đặt ghi sẵn ngày sớm nhất được chọn cho từng nhóm.
- Kỳ đang chạy và kỳ đã chốt giữ mức cũ; phiếu ghi rõ phiếu tính theo bản cài đặt nào.
- Tính lại một kỳ cũ (tháng hoặc quý) thì dùng bản cài đặt có hiệu lực ở ngày đầu kỳ đó, không dùng bản mới nhất. Vì ngày hiệu lực luôn là ngày đầu kỳ nên mỗi kỳ chỉ khớp một bản.
- Ví dụ: tháng 1 giám đốc sửa tỷ lệ bánh ổ online của Sales từ 3% xuống 2,5%. Hệ thống chỉ nhận ngày hiệu lực từ 01/04. Phiếu tháng 1, 2, 3 và quyết toán quý 1 đều tính 3%; từ phiếu tháng 4 tính 2,5%.
- Số 0 và ô để trống là hai giá trị khác nhau, ghi rõ trên từng ô (0 là không có khoản đó; để trống là chưa khai, hệ thống báo thiếu và không tự đoán).
- Có ô thử tính: nhập doanh thu giả để xem mức mới ra bao nhiêu trước khi lưu.
- Mỗi con số chỉ đọc ở một hàm; phiếu, Phiếu hoa hồng của tôi và bảng xuất cùng gọi hàm đó.

## 8. Câu hỏi

**Cho anh Việt**
- Đã chốt 17/11: tính theo ngày ghi sổ; giờ công theo bảng chấm công Phòng Nhân sự; người nhận tại bàn em quyết.
- Đã chốt 27/11: quyết toán theo quý; tại bàn 10% phần gọi thêm đã trả; mức chuẩn cho bộ phận hỗ trợ; thẻ "D1" trên Pancake, đơn chưa rõ chờ đối soát.
- Q5. Danh sách người theo bộ phận: anh Việt cho lấy từ iPOS HRM (28/11). Danh sách có tên thật nên giữ ngoài repo; bảng ghép bộ phận iPOS sang bộ phận hoa hồng ở mục 3.9. Anh Việt chốt tối 28/11: người phụ trách, nhóm thưởng của từng người và bộ phận đều là ô cài đặt anh tự chọn trên app (mục 7 tài liệu nhân sự), không chốt cứng trong chính sách.
- Q6. Đã chốt 28/11: foodapp giảm trơn (mục 3.2).
- Q7. Đã chốt 28/11: luật "làm không trọn quý" ở mục 3.0.
- Đã chốt 03/12: anh đồng ý bản 2; mọi mức phải sửa được trong Cài đặt (mục 7.1). Mức của Sales và Marketing đổi từ quý sau, mức khác đổi từ tháng sau.
- Q8. Đã chốt 28/11: người phụ trách quầy (theo điểm) và người phụ trách bếp CÓ khoản thưởng riêng, mức do anh tự đặt trong Cài đặt nhân sự (mục 3.10).

**Cho Codex, vòng 2.** Bản 1 Codex chỉ ra 10 điểm. Đối chiếu:

| Góp ý bản 1 | Sửa ở |
|---|---|
| Dời đơn qua tháng quanh mốc 600 triệu | 3.0, F5 |
| Quỹ đội tăng khi gộp bill | 3.4 quỹ đội, F16 |
| Tách giỏ hai lượt để ăn 2% cả bill | 3.4 gọi thêm, F15 |
| C1 "mức tối đa" nhân 1,25 vượt tối đa | 3.6 đổi thành mức chuẩn |
| C2 dời chi phí quảng cáo, ngoại lệ đã duyệt | 3.2 |
| C3 nhân viên tự quét QR | 3.4: chỉ tính phần khách đã trả |
| C4 vách huỷ hoàn 3% | 3.4 hệ số giảm dần, định nghĩa tỷ lệ |
| C5 thu hồi sai người, khoản treo | F2a đến F2d |
| C6 thứ tự trần, giới thiệu ngoài trần | 3.7 |
| C7 mã giới thiệu không chứng minh nơi nhận đơn | 3.8 |

**Vòng 2 trên #628 (28/11):**

| Góp ý | Sửa ở |
|---|---|
| Hoàn một phần nhiều lần bị khoá chống trùng nuốt lần sau | F2c: khoá theo chứng từ hoàn, sổ luỹ kế, trần bằng tiền đã chi |
| Người nghỉ giữa quý: hai luật chọi nhau | 3.0 "làm không trọn quý", F6, Q7. Gộp luôn người vào làm và đổi bộ phận giữa quý |
| (cùng loại, tự quét) Chạy lại quyết toán quý | 3.0: tính lại từ đầu, thay số cũ |
| Người đổi bộ phận cũng được miễn thu hồi tạm chi thừa (trên 0df97ed) | 3.0: miễn chỉ cho người nghỉ việc; đổi bộ phận thì phần thừa đi theo F2d. Đã quét: F6 chỉ nói nghỉ việc, không chỗ nào khác miễn thu hồi |
| Chọn người phụ trách quầy, bếp ngầm cấp một khoản thưởng chưa có trong chính sách (trên 196d5e7) | 3.4, 3.5: phụ trách chỉ là người duyệt, không có khoản riêng; mức 1,5 triệu chỉ ở 3.6; thêm Q8. Đã quét: tài liệu nhân sự mục 7 và ảnh cd4 sửa cùng |
| Đổi mức giữa quý: quyết toán quý dùng bản cài đặt nào (trên 2da00ef, 03/12) | 7.1: mức của Sales và Marketing chỉ đổi từ ngày đầu quý sau; ngày hiệu lực luôn là ngày đầu kỳ nên mỗi kỳ khớp một bản. Đã quét: mức nền quỹ đội (3.4) vốn đã theo quý; thưởng phụ trách (3.10) đổi từ kỳ sau, khớp luật tháng |
| (anh Việt chốt Q8 sau đó) | 3.10: thưởng phụ trách là khoản có định nghĩa riêng, tự cài, nằm trong trần 6 triệu |

Nhờ rà: các luật mới có tạo kẽ hở mới nào không, nhất là quyết toán quý khi người đổi bộ phận giữa quý, mức nền quỹ đội, và trạng thái chờ đối soát của đơn D1.
