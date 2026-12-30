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
| Số còn của cả mùa = nguồn cung (số đầu mùa, sản lượng từng ngày, vỏ hộp nhà in giao) trừ đã đặt, chờ chốt, đơn khác, trong hộp. Riêng hộp thì web lấy số nhỏ hơn giữa vỏ còn và ruột còn ghép được. Các ô nguồn cung do người gõ. Số đếm tay `chot_ton` chỉ vào bảng theo ngày, không vào số cả mùa mà web và cảnh báo dùng | `mua_vu.nguon_cung`, `con_ban_duoc`, `con_hop_thuc_te`, `hang_theo_mua`, `VagabondMuaVu.validate` |
| Một người gõ số là xong. Đếm kín, so lệch chỉ có ở kiểm bánh ngày và quầy | `kiem_cuoi_ngay.py` |
| Cảnh báo chỉ có sắp hết và bán lố, không có đang thừa | `mua_vu.canh_bao` |
| Gợi ý sản xuất lấy thẳng số thiếu, không hỏi lại số đếm | `goi_y_ycsx.py`, `viec_tu_dong._banh_thieu_ngay_mai` |
| Việc hôm nay có báo bánh mùa đang tăng hoặc mới bán, nhưng không đối chiếu với tồn bánh mùa và không báo đang giảm hay đang thừa | `phan_tich.nhan_dinh_xu_huong`, `la_mua_vu` |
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
| Giao việc lặp hằng ngày cho người đang trong ca, đúng bộ phận và quyền (Đợt 2) | Đổi người làm, nhận ngoại lệ của khách | Sản xuất gấp vượt mức anh đặt |
| Nhắc, chuyển cấp khi quá hạn | Gửi câu trả lời khách máy đã soạn | Nhân sự, lương, thưởng phạt |
| Soạn nháp bài đăng, báo cáo, phiếu xin sản xuất | Gửi phiếu xin sản xuất | Đổi giá, đổi chính sách khách |

Máy không chặn bán, ghi sổ hay xuất hoá đơn (QT-35). Máy không chấm điểm hay xếp hạng con người. Chat riêng của nhân viên mà hệ thống đang khoá với trợ lý thì trưởng phòng ảo cũng không đọc.

## 5. Chia đợt

### Đợt 1: số đúng và Marketing thấy số

1. **Một bản số bánh**: bánh ngày và bánh mùa dùng chung một hàm đọc, mỗi mã có đã đặt, đã giao, còn bán, số đếm gần nhất, ai đếm, lúc nào. Mọi màn gọi hàm này, không màn nào tự tính.
2. **Đếm kín bánh mùa**: thêm bảng bánh mùa vào Kiểm bánh cuối ngày đang có. Lệch thì quản lý Sales chốt. Số đã chốt có hiệu lực cho cả số trên web và cảnh báo; bản cũ giữ lại để tra. Cách tính:
   - Số đếm là số bánh **thật có trong tủ**, kể cả bánh đã có khách đặt mà chưa giao. Người đếm không phải tự trừ.
   - Lưu **số đếm gốc** cùng danh sách dòng đơn chưa giao tại lúc chốt, không lưu sẵn kết quả đã trừ. Mỗi lần tính lại thì đối chiếu từng dòng theo trạng thái mới nhất: dời sang ngày sau thì chuyển về lịch, huỷ thì thôi trừ, giao sau lúc chốt thì vẫn trừ.
   - Mỗi dòng đơn chỉ trừ **một lần**. Tồn đầu ngày kế tiếp = số đếm trừ đơn quá hẹn và đơn hẹn đúng ngày đếm mà chưa giao. Đơn hẹn từ ngày kế tiếp trở đi giữ trong lịch, để `cuon_ton_theo_ngay` trừ đúng ngày giao; không trừ sẵn lúc chốt.
   - Không chỉ dựa vào `_cam_tu_lich`, vì hàm này lấy đơn theo khoảng ngày nên bỏ sót đơn quá hẹn.
   - Bánh lẻ trong hộp và phép ghép hộp giữ luật cũ, ruột cũng chỉ trừ một lần.
   - Ca kiểm bắt buộc, thêm vào `thu_mua_vu_ngay.py`: đếm 100, 10 cái quá hẹn chưa giao, 20 cái đặt giao mai thì cả mùa còn bán 70. Đổi ngày giao của 20 cái đó vẫn còn 70; huỷ trước khi giao thì còn 90. Dời 10 cái quá hẹn sang mai vẫn còn 70; huỷ riêng 10 cái đó thì còn 80; giao 10 cái đó sau lúc chốt vẫn còn 70. Thử cả với hộp và đồng bộ hai lần liền.
3. **Hai luật mới trong Việc hôm nay**, dùng lại đường nhận định và giao việc đang có: đang thừa (nhịp bán không kịp hết trước ngày kết mùa hoặc hạn dùng), và số đếm đã cũ. Nhịp bán cho luật đang thừa tính riêng cho bánh mùa:
   - chỉ tính đơn mới theo **ngày khách đặt**, không theo ngày xuất hoá đơn, vì đơn đã đặt đã trừ khỏi số còn bán;
   - chỉ chia cho ngày thật sự mở bán và còn hàng;
   - chưa đủ bảy ngày bán thì ghi "chưa đủ dữ liệu", không báo. Mốc bảy ngày là đề nghị, đo trên mùa vừa rồi trước khi chốt.
4. **Nhắc đếm lại trước khi xin làm gấp** bánh mùa khi số đếm cũ hoặc đang lệch. Chỉ nhắc, vẫn gửi được, ghi lại ai gửi.
5. **Marketing thấy ngay trong Kế hoạch marketing**: bánh nào còn, nên đẩy hay nên ngưng, kèm nút soạn nháp bài đăng đang có. Chỉ gợi ý bánh đang mở bán trên web; bánh còn mà web đóng thì thành việc cho Sales mở bán.

### Đợt 2: điều hành đội Sales

1. Hai loại việc, dùng lại hai đường đang có, không thêm đường thứ ba:
   - **Việc theo ca** (đếm bánh, trả lời khách, phân công giao): khai trong việc của ca, `cong_viec.dam_bao` tự dựng, tự bỏ người nghỉ, tự đổi người khi đổi ca hay làm thay.
   - **Việc theo vấn đề** (bánh đang thừa, số lệch): là Task của Việc hôm nay, giữ tới khi xong. Hết ca chưa xong thì quản lý Sales nhận hoặc chuyển người; phải thêm bước chuyển người, vì `phan_tich.giao` gặp việc đang mở chỉ trả lại việc cũ.
2. Người nhận phải đủ ba điều, kiểm ở máy chủ: đã vào ca, đúng bộ phận, có quyền xử lý chứng từ gốc. Không ai đủ thì việc về quản lý Sales; máy không tự chia quyền để giao cho bằng được.
3. Nhắc và chuyển cấp khi quá hạn, dùng lại các luật nhắc đang có, không thêm bộ nhắc thứ hai.
4. Báo cáo năm dòng cuối ngày và việc cần anh quyết, đặt trên Hôm nay của giám đốc.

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

## 8. Codex góp ý và câu còn hỏi

Vòng 1, trên `b55a81f4`: hai góp ý, kiểm lại mã thấy đúng cả hai, đã sửa mục 2 và mục 5.

1. Số cả mùa còn gồm vỏ hộp nhà in giao và giới hạn ruột ghép được.
2. Việc hôm nay không bỏ qua hẳn bánh mùa; chỉ thiếu phần giảm và phần đối chiếu tồn.

Vòng 2, trên `62dcc79c`: bốn góp ý, kiểm lại mã thấy đúng cả bốn, đã đưa vào mục 5.

1. Số đếm phải trừ cả đơn quá hẹn chưa giao, không thì web bán lố.
2. Việc lặp theo ca đã có sẵn cơ chế, phải dùng lại.
3. Nhịp bán của bánh mùa phải tính riêng.
4. Đang trong ca chưa đủ để nhận việc, còn phải đúng bộ phận và quyền.

Góp ý QA-1120, trên `7314f43a`: đúng. Bản trước trừ đơn giao sau ngay lúc chốt rồi phép cuốn trừ thêm lần nữa; đã sửa mục 5. Góp ý tiếp trên `d529135c`: đúng, thêm lưu số đếm gốc và ca dời ngày qua mốc chốt.

Phần để lại cho lúc viết mã: phạm vi từng PR, ca kiểm trên bench cho phép trừ đơn chưa giao, và đo mốc cảnh báo trên dữ liệu mùa vừa rồi.
