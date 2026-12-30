# Đề xuất: trưởng phòng Sales ảo (30/12/2026)

Trạng thái: bản đề xuất để Codex phản biện và anh Việt chọn. Chưa viết mã, chưa giao việc cho ai.

## 1. Anh Việt cần gì

Một trưởng phòng chạy trên app, điều hành quản lý Sales và đội Sales mỗi ngày. Trước hết phải hết ba việc đang đau:

1. Đếm bánh mùa sai, sản xuất gấp, rồi thành thừa.
2. Không ai trả lời ngay được bánh mùa đã bán bao nhiêu, còn bao nhiêu.
3. Marketing không biết bánh nào còn nên không biết đăng gì, vì Sales không có thời gian báo.

## 2. Vì sao đếm sai mà không ai chặn được

Đọc từ mã trên main `4c523d4`. Đây là các lỗ hổng đường đi, chưa phải kết luận ai đếm sai lúc nào.

| Lỗ hổng | Chỗ trong mã |
| --- | --- |
| Số còn của cả mùa = đã sản xuất trừ đã đặt, chờ chốt, đơn khác, trong hộp. Phần đã sản xuất do người gõ. Số đếm tay `chot_ton` chỉ vào bảng theo ngày, không vào số cả mùa mà web và cảnh báo dùng | `mua_vu.con_ban_duoc`, `mua_vu.hang_theo_mua`, `VagabondMuaVu.validate` |
| Một người gõ số là xong. Đếm kín, so lệch chỉ có ở kiểm bánh ngày và quầy | `kiem_cuoi_ngay.py` |
| Cảnh báo chỉ có sắp hết và bán lố, không có đang thừa | `mua_vu.canh_bao` |
| Gợi ý sản xuất lấy thẳng số thiếu, không hỏi lại số đếm | `goi_y_ycsx.py`, `viec_tu_dong._banh_thieu_ngay_mai` |
| Bảng Việc hôm nay bỏ qua bánh mùa | `phan_tich.py`, `la_mua_vu` |
| Phần Marketing không đọc số bánh nào | `ke_hoach_marketing.py`, `y_tuong_marketing.py`, `bai_dang.py` |

## 3. Trưởng phòng ảo là gì

Không phải một khung chat, không phải màn mới. Là một nhịp việc có người chịu trách nhiệm, đặt trên hai màn đang có: **Việc hôm nay** (đội Sales nhìn) và **Hôm nay của giám đốc** (anh Việt nhìn).

Số và luật do máy tính bằng phép cố định, giải thích được. AI chỉ viết câu chữ từ số đã tính, không tự nghĩ ra số, không tự quyết.

| Lúc | Máy làm | Người làm |
| --- | --- | --- |
| Đầu ca | Bảng đã đặt, đã giao, còn bán, thừa, thiếu; việc của từng người đang trong ca | Mở app thấy việc của mình |
| Trong ngày | Nhắc đúng người: khách chờ trả lời, đơn chưa trả tiền, đơn chưa phân công giao, bánh sắp hết hoặc đang thừa | Bấm làm hoặc bỏ qua kèm lý do |
| Trước khi xin làm gấp bánh mùa | Nhắc đếm lại, đặt số đếm cạnh số máy tính | Người thứ hai đếm không thấy số máy; quản lý Sales xác nhận |
| Cuối ngày | Mời đếm, chỉ chỗ lệch, soạn báo cáo năm dòng cho giám đốc và việc ngày mai | Đếm, giải thích chỗ lệch |

Việc để quá hạn: nhắc người giữ việc một lần, sau đó lên quản lý Sales, cuối ngày mới vào báo cáo giám đốc. Không nhắn vào nhóm Zalo.

## 4. Ai quyết việc gì

| Máy tự làm | Quản lý Sales quyết | Anh Việt quyết |
| --- | --- | --- |
| Gom số, đối chiếu, chỉ chỗ lệch | Chốt số đếm sau khi so lệch | Giảm giá, xả hàng, tặng |
| Giao việc lặp hằng ngày theo người đang trong ca | Đổi người làm, nhận ngoại lệ của khách | Sản xuất gấp vượt mức anh đặt |
| Nhắc, chuyển cấp khi quá hạn | Gửi câu trả lời khách máy đã soạn | Nhân sự, lương, thưởng phạt |
| Soạn nháp bài đăng, báo cáo, phiếu xin sản xuất | Gửi phiếu xin sản xuất | Đổi giá, đổi chính sách khách |

Máy không chặn bán, ghi sổ hay xuất hoá đơn (QT-35). Máy không chấm điểm hay xếp hạng con người. Chat riêng của nhân viên mà hệ thống đang khoá với trợ lý thì trưởng phòng ảo cũng không đọc.

## 5. Chia đợt

### Đợt 1: số đúng và Marketing thấy số

1. **Một bản số bánh**: bánh ngày và bánh mùa dùng chung một hàm đọc, mỗi mã có đã đặt, đã giao, còn bán, số đếm gần nhất, ai đếm, lúc nào. Mọi màn gọi hàm này, không màn nào tự tính.
2. **Đếm kín bánh mùa**: thêm bảng bánh mùa vào Kiểm bánh cuối ngày đang có. Lệch thì quản lý Sales chốt. Số đã chốt có hiệu lực cho cả số trên web và cảnh báo; bản cũ giữ lại để tra.
3. **Hai cảnh báo mới**: đang thừa (nhịp bán không kịp hết trước ngày kết mùa hoặc hạn dùng), và số đếm đã cũ.
4. **Nhắc đếm lại trước khi xin làm gấp** bánh mùa khi số đếm cũ hoặc đang lệch. Chỉ nhắc, vẫn gửi được, ghi lại ai gửi.
5. **Marketing thấy ngay trong Kế hoạch marketing**: bánh nào còn, nên đẩy hay nên ngưng, kèm nút soạn nháp bài đăng đang có. Chỉ gợi ý bánh đang mở bán trên web; bánh còn mà web đóng thì thành việc cho Sales mở bán.

### Đợt 2: điều hành đội Sales

1. Việc lặp hằng ngày tự giao cho người đang trong ca, không chờ bấm Giao việc.
2. Nhắc và chuyển cấp khi quá hạn, dùng lại các luật nhắc đang có, không thêm bộ nhắc thứ hai.
3. Báo cáo năm dòng cuối ngày và việc cần anh quyết, đặt trên Hôm nay của giám đốc.

### Đợt 3: nhân sang phòng khác

Chỉ làm khi Sales dùng thật bốn tuần và các số ở mục 6 tốt lên. Marketing trước, rồi Bếp.

## 6. Biết có tác dụng bằng cách nào

- Chênh giữa số đếm kín và số máy, theo tuần.
- Số lần xin làm gấp rồi cuối mùa còn thừa đúng mã đó.
- Tỷ lệ việc xong đúng hạn, tỷ lệ bỏ qua và lý do. Bỏ qua nhiều nghĩa là luật nhắc sai, phải sửa luật.
- Thời gian khách chờ câu trả lời đầu tiên.
- Bao nhiêu bài đăng được soạn từ gợi ý bánh còn.

Chạy thử hai tuần ở chế độ chỉ hiện, chưa tự giao việc, để đo nhắc đúng hay sai trước khi bật Đợt 2. Có một công tắc tắt toàn bộ.

## 7. Rủi ro và phụ thuộc

- **Số nguồn sai thì giao việc sai**: vì vậy Đợt 1 làm số trước, điều hành sau.
- **Nhắc nhiều thành nhờn**: có trần số việc máy giao mỗi người mỗi ngày, đo trên dữ liệu thật trước khi đặt.
- **Đơn đổi chỗ từ 01/01/2027**: mọi đơn lên ERP. Bản số bánh phải lấy từ sổ đơn chung, không xây trên đường đọc đơn cũ.
- **Việc đang mở**: PR 1234 (nhắn lại khách hỏi dở), 1243 (tin Zalo của giám đốc), 1249 (bánh có sẵn trong Đơn hàng). Đợt 1 chờ 1249 vì cùng đụng phần số bánh.
- **Chi phí AI**: chỉ tốn ở phần viết chữ, dùng trần chi tiêu AI đang có. Hết trần thì báo cáo vẫn ra số, chỉ mất câu chữ.

## 8. Câu hỏi cho Codex

1. Số đếm bánh mùa đã chốt nên vào số cả mùa bằng cách nào để không trừ hai lần đơn đã đặt chưa giao, và không vỡ phần bánh lẻ nằm trong hộp?
2. Bảng ở mục 2 có chỗ nào đọc sai mã không?
3. Đợt 1 có phần nào trùng với việc đang có hoặc PR đang mở không?
4. Cảnh báo đang thừa tính theo nhịp bán nào thì ít báo nhầm nhất cho bánh chỉ bán vài tuần?
5. Tự giao việc theo người đang trong ca có rủi ro gì về quyền và về người đổi ca giữa ngày?
6. Có cách nào nhỏ hơn mà vẫn giải được cả ba việc ở mục 1 không?
