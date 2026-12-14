# Trợ lý trả lời khách: đề xuất nâng cấp (14/12/2026)

Tóm tắt cho anh Việt:

- **Vấn đề:** anh bật chế độ "Duyệt tin quan trọng" và nhắn thử từ Zalo ngày 14/12. Câu hỏi vị Panettone lúc 14:02 tới 14:14 mới có trả lời: một đoạn chữ dài bị Zalo cắt "Xem thêm", lời chào gọi khách theo tên Zalo. Khung Gợi ý cho Sales còn hiện tóm tắt của lượt thử cũ. Trợ lý chỉ biết tên và giá món, chưa học văn phong của Sales thật.
- **Việc đề xuất:** chia 5 PR. Một: chẩn đoán rõ vì sao chậm hay không gửi, chia lượt hỏi, xưng hô đúng, dùng Gửi món. Hai: hồ sơ sản phẩm. Ba: học văn phong từ Sales thật. Bốn: bộ đề thi, so mô hình (kể cả Muse của Meta). Năm: trả lời mềm về ngày còn nhận.
- **Kết quả anh sẽ thấy:** khách hỏi vị, giá, cỡ, giờ giao được trả lời trong khoảng 1 phút bằng thẻ món có ảnh và một câu ngắn, xưng hô đúng anh hay chị. Chốt đơn, đổi ngày, khiếu nại vẫn chờ Sales duyệt.
- **Anh cần quyết:** 8 điểm ở mục 6.

Tài liệu này chỉ là đề xuất, chưa có dòng code nào. Mọi ví dụ hội thoại trong tệp là dữ liệu giả. Đã sửa theo vòng rà đầu của Codex (mục 2, 3.1, 3.3).

## 1. Trợ lý đang học từ đâu (đọc code main v807)

| Nguồn | Hiện có | Thiếu |
|---|---|---|
| Sổ tay Sales | Một ô chữ trong Cài đặt trợ lý, tối đa 30.000 ký tự (`hop_thu_tro_ly.soan`) | Không chia mục, không biết đoạn nào cũ, không ai được nhắc khi thiếu |
| Món và giá | 80 món bán nhiều nhất 30 ngày qua, chỉ tên và giá niêm yết (`_mon_dang_ban`) | Không có vị, cỡ, thành phần, dị ứng, bảo quản, thời gian đặt trước. Bánh mùa mới chưa bán nhiều thì không có trong danh sách |
| Hội thoại | 20 tin gần nhất (trợ lý soạn), 40 tin gần nhất (Gợi ý cho Sales) | Không chia lượt hỏi, nên lượt mới lẫn với tin thử hay đơn cũ |
| Văn phong | Luật xưng "em", gọi anh/chị, tối đa 4 câu | Không có câu mẫu thật nào của Sales. Không học từ câu Sales sửa lại |
| Xưng hô | Chip Gọi: Anh/Chị trên hội thoại (`tin_tu_dong.xung_cua`), giới tính hồ sơ khách, máy đoán từ tin | Khách mới chưa rõ thì trợ lý không hỏi, có khi gọi theo tên kênh |
| Gửi món | Nút Gửi món của Sales gửi thẻ ảnh, giá, link theo từng kênh (v764) | Trợ lý không dùng được, chỉ gửi chữ |
| Còn bánh, ngày nhận | Không có. Luật cứng bắt chuyển Sales | Web đã có số còn nhận theo ngày (`ton_don_web`), trợ lý chưa dùng |

Nguồn mô tả món đã có sẵn trong repo, chỉ chưa nối vào trợ lý: `Item.description`, mô tả trang /mon (`hop_thu_don` dùng cho Gửi món), bánh theo mùa (`mua_vu`), tệp `/llms.txt` (`llms_web.py`).

## 2. Vì sao hôm nay trợ lý chậm hoặc không gửi

1. **"Anh muốn đặt bánh" (13:57):** chờ duyệt là đúng thiết kế, bị chặn ba lớp: chữ "đặt bánh" vào nhóm Nhận đơn; chủ đề `dat_don` không thuộc 4 chủ đề tự gửi; luật cứng số 3 bắt `can_nguoi`.
2. **"Panettone vị gì" (14:02), có trả lời lúc 14:14:** chưa biết câu đó do trợ lý tự gửi hay Sales bấm, và trễ ở đâu. Theo code, có nhiều nhánh dừng IM LẶNG, không ghi Error Log (Codex #774), nên chỉ đọc Error Log là chưa đủ:
   - `soan()` dừng khi công tắc tổng tắt, hội thoại `cho_tra_loi = 0`, đã có câu soạn mới hơn tin khách, hoặc đạt trần 400 câu một ngày;
   - `quyet_gui()` giữ lại khi kênh Zalo chưa bật tự gửi, ngoài giờ, trợ lý tự báo `can_nguoi`, dính nhóm quan trọng, hay chủ đề không thuộc 4 chủ đề;
   - `doc_mot()` của Gợi ý dừng khi công tắc Gợi ý tắt, chưa có khoá AI, hoặc hết ngân sách tự đọc `con_luot_tu_dong()` (dùng chung trần với Điền từ chat, chừa 60 lượt cho Sales bấm tay);
   - hàng việc nền `short` đông hay việc trùng `job_id` có thể làm chậm.
   Cần phân biệt "không soạn", "soạn nhưng không gửi" và "gửi chậm". Xem mục 3.2.
3. **Tóm tắt cũ:** Gợi ý đọc 40 tin gần nhất của cả hội thoại, gồm lượt thử Codex 11/12. Khi chờ đọc lại, màn vẫn hiện tóm tắt cũ kèm "đang đọc", và hiện mãi nếu lượt đọc dừng im lặng.
4. **Câu trả lời dài:** trợ lý viết hết 3 vị kèm giá vào một tin, Zalo cắt "Xem thêm". Trong khi đã có Gửi món gửi thẻ có ảnh.
5. **Gọi theo tên kênh:** lời chào "anh Viet Nguyen" lấy tên Zalo. Luật đã chốt là gọi "anh" hoặc "chị".

## 3. Đề xuất

### 3.1 Lượt hiển thị và yêu cầu đang xử lý (PR 1)

Sửa theo Codex: không dùng một ranh giới chung để cắt mọi thứ, vì khách có thể chọn món hôm nay, 2 ngày sau mới gửi địa chỉ, hoặc ngay sau khi lên đơn lại xin sửa, huỷ chính đơn đó.

- **Yêu cầu đang xử lý** giữ nguyên ngữ cảnh: món, ngày, địa chỉ khách đã nói, và tham chiếu đơn gần nhất (mã đơn, ngày nhận, trạng thái, đã huỷ chưa). Chỉ bỏ khi đơn đã giao xong, đã huỷ, hoặc Sales bấm "Đóng yêu cầu". Tự điền nháp vẫn theo mốc đơn đã lên như hiện tại (`loc_dien`), không theo thời gian im lặng.
- **Lượt hiển thị** cho tóm tắt Gợi ý: bắt đầu khi khách nhắn lại sau khi yêu cầu trước đã đóng, hoặc im hơn 24 giờ mà không có yêu cầu nào mở. Tóm tắt lượt mới mở đầu bằng một dòng về yêu cầu, đơn còn mở (nếu có).
- Khi đang đọc lại thì ẩn tóm tắt cũ. Quá 3 phút chưa có kết quả thì hiện lý do (mục 3.2), không để "đang đọc" mãi.
- Một hàm duy nhất cho trợ lý soạn, Gợi ý và tự điền đọc ngữ cảnh (sổ mẫu lỗi loại 3).

### 3.2 Nhật ký quyết định của trợ lý (PR 1)

- Mỗi tin khách ghi một dòng trạng thái lên hội thoại: "không soạn: <lý do>", "soạn xong, chờ duyệt: <lý do>", "đã tự gửi lúc HH:MM", "lỗi gọi AI". Lý do lấy đúng nhánh trong code (mục 2.2), kể cả các nhánh hiện dừng im lặng.
- Thẻ "Trợ lý soạn sẵn, chờ duyệt" ghi lý do một dòng: "Nhóm Nhận đơn", "Kênh Zalo chưa bật tự gửi", "Ngoài giờ", "Trợ lý không chắc", "Hết lượt trong ngày".
- Ghi thời điểm tin khách tới, lúc bắt đầu soạn, lúc gửi, để thấy trễ nằm ở hàng việc nền hay ở AI.
- Lỗi lặp trên 5 lần trong 10 phút thì báo quản lý Sales qua nhóm Zalo kèm việc cần làm.

### 3.3 Tách "muốn đặt" khỏi "chốt đơn" (PR 1)

Sửa theo Codex: xét trên cả yêu cầu đang xử lý, không chỉ câu cuối.

- Chủ đề `muon_dat` chỉ áp khi cả yêu cầu đang xử lý CHƯA có món, ngày hay số lượng. Khách đã nói món và ngày ở tin trước rồi mới nhắn "anh muốn đặt bánh" thì vẫn là chốt đơn, chờ duyệt.
- Kiểm ở máy chủ, không tin riêng chủ đề mô hình trả: từ khoá nhóm Nhận đơn quét trên mọi tin khách của yêu cầu, và câu tự gửi `muon_dat` chỉ được hỏi thông tin (ngày nhận, giao hay lấy tại quầy, món) và gửi link đặt trước hay form. Câu có chữ xác nhận ("em nhận đơn", "đã lên đơn", "chốt", số tiền tổng, mã QR) thì chặn tự gửi, về chờ duyệt.
- Chốt đơn, đổi ngày, đổi món, đặt cọc vẫn chờ duyệt như cũ.

### 3.4 Xưng hô với khách mới (PR 1, anh Việt 14/12)

- Khách mới, chưa rõ anh hay chị (chip Gọi chưa chọn, hồ sơ chưa có giới tính, máy chưa đoán chắc): câu đầu tiên trợ lý hỏi "Dạ em đang nói chuyện với anh hay chị <tên kênh> ạ?". Tên kênh chỉ dùng trong câu hỏi này.
- Khách trả lời "anh", "chị", hay tự xưng trong tin sau: máy tự gán chip Gọi: Anh hoặc Gọi: Chị cho hội thoại (`luu_xung_ho`), từ đó mọi câu (trợ lý, tin tự động) xưng theo.
- Không bao giờ gọi khách theo tên kênh trong câu thường, không gọi "mình".
- Câu hỏi xưng hô được tự gửi ở mọi chế độ trừ Duyệt từng tin, chỉ một lần mỗi hội thoại. Câu trả lời của trợ lý cho câu hỏi đầu của khách gửi tiếp sau khi biết xưng hô, hoặc gửi kèm ngay nếu khách đã hỏi cụ thể.

### 3.5 Trợ lý dùng Gửi món (PR 1, anh Việt 14/12)

- Khách hỏi món, vị, giá, cỡ: trợ lý trả về danh sách mã món cần gửi kèm một câu ngắn (tối đa 2 câu), máy gửi thẻ món qua đúng đường của nút Gửi món (ảnh, giá theo cỡ, link /mon, đúng khuôn từng kênh), không gửi đoạn chữ dài.
- Tối đa 3 thẻ một lượt. Nhiều hơn thì gửi link nhóm (ví dụ trang /in-season).
- Câu soạn chờ duyệt cũng hiện thẻ món kèm theo để Sales bấm Gửi một lần.

### 3.6 Hồ sơ sản phẩm cho trợ lý (PR 2)

- Một nguồn `ho_so_mon_cho_ai()`: tên, giá theo cỡ, vị chính, thành phần, dị ứng (hạt, gluten, sữa, cồn), bảo quản, dùng trong bao lâu, đặt trước bao lâu, ảnh, link /mon. Lấy từ mô tả danh mục, trang /mon và bánh theo mùa, cùng nguồn với Gửi món.
- Tra món theo chữ khách nhắc và lấy thêm món cùng nhóm, thay vì nhồi 80 món vào mọi câu. Bánh đang bán theo mùa luôn có mặt. Đây cũng là cách giảm tiền AI nhiều nhất.
- Món thiếu mô tả: màn Cài đặt trợ lý hiện "Món trợ lý chưa đủ thông tin" để Marketing điền ở đúng chỗ điền mô tả web.
- Ô `dua_tren` ghi nguồn ("Hồ sơ món Panettone") để Sales kiểm nhanh.

### 3.7 Học văn phong từ Sales thật (PR 3)

- **Thư viện câu hay:** nút "Lưu làm câu mẫu" trên tin Sales đã gửi, quản lý Sales duyệt. Trợ lý lấy 5 tới 8 câu mẫu cùng chủ đề làm ví dụ (học qua ví dụ, không huấn luyện lại mô hình).
- **Học từ chỗ Sales sửa:** lưu cặp "trợ lý viết / Sales gửi". Mỗi tuần gom chỗ sửa lặp lại thành gợi ý thêm vào sổ tay, quản lý bấm nhận hay bỏ.
- **Đánh giá nhanh:** "Tốt" và "Chưa tốt" kèm chip lý do (sai giá, giọng cứng, thiếu ý, dài quá).
- **Nhập hội thoại cũ:** 200 hội thoại Pancake chốt được đơn, che tên và số điện thoại, rút thành câu mẫu theo chủ đề. Dữ liệu chỉ nằm trên site, không vào repo.
- **Sổ tay chia mục** (giao hàng, thanh toán, bảo quản, quà doanh nghiệp, câu kết), mỗi mục có ngày cập nhật, quá 60 ngày thì nhắc xem lại.
- **Luật giọng:** mở bằng "Dạ", xưng "em", gọi theo mục 3.4, tối đa 2 câu khi có thẻ món, 4 câu khi không, tối đa một biểu tượng cảm xúc, câu kết mời khách làm bước tiếp.

### 3.8 Bộ đề thi, so mô hình, nới quyền theo chủ đề (PR 4)

- 60 câu hỏi giả theo dạng hỏi thật (giá, vị, cỡ, giao, dị ứng, khiếu nại, đổi ngày, tiếng Anh, khách chưa rõ anh/chị), kèm ý bắt buộc và điều cấm.
- Chạy mỗi khi đổi sổ tay hay mô hình, ra bảng điểm theo chủ đề.
- **So mô hình:** thêm Muse Ember của Meta (Meta Model API) vào ô chọn mô hình chung để so với mô hình đang dùng trên cùng bộ đề tiếng Việt. Muse Ember rẻ hơn nhiều, nhưng Meta chưa công bố chất lượng tiếng Việt và vùng được dùng. Không dùng bản "Contributor" vì Meta được lấy nội dung để huấn luyện. Việc rẻ (xếp loại chat, Gợi ý) có thể chuyển trước nếu đạt; câu gửi khách giữ mô hình điểm cao hơn. Meta Business Agent (AI trả lời ngay trong Messenger, Instagram) không thay được vì không có Zalo và không đọc dữ liệu ERP.
- Báo cáo tuần: tỉ lệ gửi nguyên văn, sửa, bỏ theo chủ đề. Chủ đề đạt trên 90% gửi nguyên văn trong 2 tuần thì đề xuất anh cho tự gửi, anh bấm duyệt.

### 3.9 Còn nhận đơn ngày nào (PR 5)

- Trợ lý đọc số còn nhận theo ngày của web (một nguồn với trang đặt bánh), trả lời mềm: "Dạ hiện web còn nhận Panettone cho ngày 20/12 ạ". Không giữ chỗ, không chốt.
- Ngày đã hết thì gợi ý ngày gần nhất còn nhận và chuyển Sales.

### 3.10 Kịch bản theo dạng khách hỏi thật (PR 1 và PR 3)

Bản đầu rút từ 37 hội thoại Facebook đọc ngày 06/12 (khoảng 2/3 tới từ quảng cáo Noel) và lượt thử Zalo 14/12. Sẽ dò thêm hội thoại Chat tư vấn khách trên site và Pancake để đếm tần suất từng kịch bản và tìm kịch bản còn thiếu.

**Nguyên tắc chung (anh chốt 14/12):** trợ lý luôn dùng trước thông tin tiệm đã biết về khách (xưng hô, Sổ địa chỉ, đơn cũ, món hay mua) để hỏi đúng và gọn, ví dụ "giao tới địa chỉ A hay B ạ?" thay vì hỏi lại từ đầu. Hỏi ngày nhận trước rồi mới tư vấn món.

Mỗi mục dưới đây có: vài câu khách hay nhắn, câu trợ lý trả lời mẫu, chủ đề và có tự gửi không. Giá, giờ, phí trong câu mẫu chỉ để minh hoạ; trợ lý lấy số thật từ bảng món, sổ tay và dữ liệu web lúc trả lời. "Thẻ món" là thẻ ảnh có tên, giá, nút đặt như nút Gửi món.

**1. Giá một bánh mùa (Panettone, khúc cây)** (anh đã duyệt 14/12)
- Khách: "Panettone bao nhiêu vậy shop?", "Bánh khúc cây giá sao em?", "Cho chị xin giá bánh Noel"
- Trợ lý: [thẻ món Classic Panettone] + "Dạ Classic Panettone bên em 780.000đ ạ. Anh/chị mua để dùng hay làm quà ạ?"
- Chủ đề hoi_gia. Tự gửi: Có

**2. Các vị khác nhau thế nào**
- Khách: "Panettone có mấy vị?", "Vị nào ngon nhất em?", "Khúc cây vị nào ít ngọt?"
- Trợ lý: "Dạ Panettone bên em có 3 vị ạ:
  - Classic: vỏ cam, nho khô, vị truyền thống Ý.
  - Chocolate: socola đen, hợp người thích đậm.
  - (vị thứ ba theo bảng món).
  Anh/chị thích vị truyền thống hay mới lạ ạ?" + thẻ các món
- Chủ đề hoi_vi. Tự gửi: Có

**3. Menu, có bánh gì** (anh sửa 14/12)
- Khách: "Cho em xin menu", "Shop có bánh gì vậy?", "Mùa này có gì mới không?"
- Trợ lý, bước 1 hỏi ngày nhận trước: "Dạ anh/chị định nhận bánh ngày nào ạ? Em kiểm bánh còn nhận cho ngày đó rồi gửi anh/chị ngay."
- Bước 2, khách báo ngày: trợ lý đối chiếu bảng Kiểm bánh (số còn nhận theo ngày, một nguồn với trang đặt bánh), rồi gửi: "Dạ ngày 20/12 bên em còn nhận các bánh này ạ" + thẻ các món còn nhận + "Anh/chị đặt qua web ở đây giúp em: [link]. Đơn đầu tiên đặt trên web được giảm 50.000đ ạ."
- Ngày đã hết bánh: báo mềm, gợi ý ngày gần nhất còn nhận và chuyển Sales.
- Chủ đề tu_van_chon (mới). Tự gửi: Có, sau khi qua bộ đề. Bước 2 cần phần đọc số còn nhận theo ngày (mục 3.9, PR 5).

**4. Bánh sinh nhật, chưa biết chọn** (theo nguyên tắc hỏi ngày trước)
- Khách: "Tư vấn giúp chị bánh sinh nhật", "Sinh nhật bé 5 tuổi nên đặt bánh nào?", "Bánh cho 10 người thì sao em?"
- Trợ lý: "Dạ anh/chị định nhận bánh ngày nào, tiệc khoảng bao nhiêu người và thích vị gì (socola, trái cây, ít ngọt) ạ?" Khách trả lời xong thì đối chiếu bánh còn nhận ngày đó: "Dạ với 10 người ngày 20/12, em gợi ý 2 mẫu này ạ" + 2 thẻ món + link web, đơn đầu trên web giảm 50.000đ
- Chủ đề tu_van_chon (mới). Tự gửi: Có, sau khi qua bộ đề

**5. Ưu đãi, voucher đơn đầu web**
- Khách: "Có khuyến mãi gì không em?", "Đặt web có giảm không?", "Mã giảm giá còn dùng được không?"
- Trợ lý: "Dạ đơn đầu tiên đặt trên web bên em được ưu đãi theo chương trình đang chạy (theo sổ tay) ạ. Anh/chị đặt ở đây: [link]"
- Chủ đề hoi_gia, nhóm Giảm giá. Tự gửi: Chờ duyệt (nhóm Giảm giá luôn chờ)

**6. Có giao không, giờ giao, phí** (anh sửa 14/12)
- Khách: "Có ship Quận 7 không?", "Giao trong ngày được không em?", "Phí ship bao nhiêu?"
- Khách đã có địa chỉ trong Sổ địa chỉ: "Dạ chị muốn giao tới 12 Nguyễn Huệ, Q1 hay 45 Lê Lợi, Q3 như các lần trước ạ? Em kiểm tra phí giao cho chị ngay." (một địa chỉ thì hỏi đúng địa chỉ đó)
- Khách chưa có địa chỉ: "Dạ bên em giao trong bán kính cho phép để đảm bảo bánh tới nơi đẹp nhất ạ. Anh/chị cho em xin địa chỉ cụ thể để em kiểm tra giúp anh/chị nhé."
- Chủ đề gio_giao. Tự gửi: Có. Báo phí cụ thể thì Sales (sau này trợ lý tự tra phí khi có PR C)
- An toàn: chỉ nhắc địa chỉ khi hội thoại đã nối đúng hồ sơ khách, và chỉ ghi số nhà, đường, quận (không ghi tên người nhận, số điện thoại).

**7. Hôm nay có sẵn bánh không**
- Khách: "Hôm nay còn bánh không em?", "Ghé quán giờ mua được không?", "Còn croissant không shop?"
- Trợ lý: "Dạ hôm nay quán còn Croissant và Pain au chocolat ạ. Số lượng thay đổi theo giờ, anh/chị ghé sớm giúp em nhé."
- Chủ đề con_banh (mới, cần PR 5). Tự gửi: Sau PR 5

**8. Muốn đặt, chưa nói gì thêm**
- Khách: "Anh muốn đặt bánh", "Cho chị đặt 1 cái", "Đặt bánh sao em?"
- Trợ lý: "Dạ anh/chị định nhận bánh ngày nào ạ? Em kiểm ngày còn nhận rồi gửi anh/chị mẫu phù hợp."
- Chủ đề muon_dat (mới). Tự gửi: Có (mục 3.3), không kèm thẻ món

**9. Đã đủ món, ngày, địa chỉ**
- Khách: "Chị lấy 1 Classic Panettone, giao 20/12 lúc 10h, 12 Nguyễn Huệ Q1"
- Trợ lý: không gửi khách. Gợi ý cho Sales: "Khách đã đủ món, ngày, địa chỉ. Bấm Tạo đơn (đã điền sẵn)."
- Chủ đề dat_don. Tự gửi: Chờ duyệt, Sales chốt

**10. Xin số tài khoản, không quét được QR**
- Khách: "Cho chị xin số tài khoản", "Mã QR không quét được em ơi"
- Trợ lý (bản nháp cho Sales): "Dạ em gửi lại mã QR của đúng đơn cho anh/chị ngay ạ." Không bao giờ gõ số tài khoản.
- Chủ đề thanh_toan (mới). Tự gửi: Chờ duyệt

**11. Hỏi đơn đã đặt**
- Khách: "Đơn của anh giao chưa em?", "Bánh chị đặt hôm qua khi nào tới?"
- Trợ lý (bản nháp): "Dạ đơn của anh/chị giao ngày 20/12, khung 9h-11h, hiện đang chuẩn bị ạ."
- Chủ đề hoi_don (mới). Tự gửi: Chờ duyệt (tránh báo nhầm đơn người khác)

**12. Xin ảnh bánh hoàn thiện**
- Khách: "Làm xong chụp hình giúp chị nha", "Cho anh xem bánh trước khi giao"
- Trợ lý (bản nháp): "Dạ bánh làm xong em nhờ Bếp chụp gửi anh/chị trước khi giao ạ."
- Chủ đề khac. Tự gửi: Chờ duyệt

**13. Đi xa, bảo quản**
- Khách: "Bánh để được mấy ngày?", "Mang ra Hà Nội được không?", "Có cần để tủ lạnh không em?"
- Trợ lý: "Dạ Panettone để nhiệt độ phòng được khoảng 2 tuần, nơi khô mát ạ. Bánh kem thì giữ ngăn mát và dùng trong 2 ngày (theo sổ tay). Anh/chị mang đi xa thì em đóng thêm túi giữ lạnh nhé."
- Chủ đề bao_quan (mới). Tự gửi: Có, sau khi qua bộ đề

**14. Nến, dĩa, thiệp, sash** (anh sửa 14/12)
- Khách: "Có kèm dĩa không em?", "Cho chị xin dĩa muỗng", "Thêm thiệp bao nhiêu?", "Có nến không em?"
- Dĩa giấy, nĩa gỗ: chỉ tặng khi khách yêu cầu, không tự gửi kèm. Khách xin thì trợ lý đề xuất số bộ theo cỡ bánh hay số người đã biết: "Dạ em gửi kèm 10 bộ dĩa giấy và nĩa gỗ, vậy đủ cho anh/chị chưa ạ?"
- Khách hỏi vì sao không có sẵn: "Dạ bên em theo chính sách hạn chế dụng cụ ăn uống dùng một lần, nên chỉ gửi khi anh/chị cần ạ. Anh/chị cần bao nhiêu bộ em chuẩn bị nhé."
- Nến, thiệp, sash: giá và cách tính theo hồ sơ món, kèm thẻ món nếu là món bán: "Dạ thiệp viết tay bên em [giá theo hồ sơ món] ạ. Anh/chị muốn ghi lời chúc gì em ghi chú vào đơn nhé."
- Số bộ dĩa khách chốt được ghi vào ghi chú đơn (Sales hoặc tự điền nháp đơn).
- Chủ đề hoi_gia. Tự gửi: Có

**15. Công ty đặt quà, xin VAT**
- Khách: "Công ty chị muốn đặt 50 hộp quà Tết", "Có xuất hoá đơn VAT không em?"
- Trợ lý (bản nháp): "Dạ bên em có nhận quà doanh nghiệp và xuất hoá đơn VAT ạ. Anh/chị cho em xin số lượng, ngày nhận để bạn phụ trách báo giá nhé."
- Chủ đề dat_don, nhóm Quà doanh nghiệp. Tự gửi: Chờ duyệt

**16. Chê bánh, giao trễ, giao sai**
- Khách: "Sao giờ chưa giao?", "Bánh bị móp rồi", "Giao sai vị rồi em"
- Trợ lý (bản nháp): "Dạ em xin lỗi anh/chị ạ. Em báo bạn phụ trách xử lý ngay và phản hồi anh/chị trong ít phút."
- Chủ đề khieu_nai. Tự gửi: Chờ duyệt, Sales xử lý ngay

**17. Khách viết tiếng Anh**
- Khách: "Hi, do you deliver to District 2?", "How much is the panettone?"
- Trợ lý: "Hi! Yes, we deliver across Ho Chi Minh City. May I know your delivery date?"
- Chủ đề theo câu hỏi. Tự gửi: Theo công tắc nhóm Tiếng Anh

**18. Trả lời story, bài đăng**
- Khách: "Đẹp quá", "Bánh này còn không?", (thả tim)
- Trợ lý: "Dạ em cảm ơn anh/chị ạ. Anh/chị đang tìm bánh cho dịp gì ạ?"
- Chủ đề chao_hoi. Tự gửi: Có

**19. Khách mới, chưa rõ anh hay chị**
- Khách nhắn tin đầu tiên, chưa có xưng hô.
- Máy gửi: "Dạ em đang nói chuyện với anh hay chị Viet Nguyen ạ?" Khách trả lời "anh" hay "chị" thì tự gán Gọi Anh/Gọi Chị.
- Không qua mô hình. Tự gửi: Có (đã làm trong PR 775)

**20. Đặt bàn, giờ mở cửa, địa chỉ quán**
- Khách: "Quán mở mấy giờ?", "Địa chỉ quán ở đâu em?", "Đặt bàn 4 người tối nay được không?"
- Trợ lý: "Dạ quán mở 7h tới 22h, ở (địa chỉ từ web) ạ. Anh/chị đặt bàn ở đây giúp em: [link /dat-ban]"
- Chủ đề thong_tin_quan (mới). Tự gửi: Có, sau khi qua bộ đề

**21. Khách im sau khi nhận link hay báo giá**
- Khách đã nhận link hay báo giá, 1 ngày không trả lời.
- Gợi ý cho Sales câu nhắc: "Dạ anh/chị đã chọn được bánh chưa ạ? Ngày 20/12 bên em sắp ngưng nhận đơn do đã nhiều đơn hàng, anh/chị đặt sớm giúp em để giữ được ngày nhận nhé." Câu "sắp ngưng nhận đơn" chỉ dùng khi bảng Kiểm bánh cho ngày đó thật sự gần hết; còn nhiều thì chỉ hỏi thăm, không hối. (anh sửa 14/12)
- Không áp chủ đề. Không tự gửi, Sales bấm gửi

Sửa theo Codex vòng 3: ở chế độ Duyệt tin quan trọng chỉ 4 chủ đề `hoi_gia`, `hoi_vi`, `gio_giao`, `chao_hoi` được tự gửi (`CHU_DE_THUONG`), còn `khac` luôn chờ duyệt. Không mở `khac`. Các ô "Có" có chủ đề mới cần thêm đúng chủ đề đó vào danh sách được tự gửi, mỗi chủ đề một ca kiểm `quyet_gui` (tự gửi khi đúng chủ đề, chờ duyệt khi dính nhóm quan trọng hay `can_nguoi`):

- `bao_quan` (kịch bản 13): bảo quản, dùng trong bao lâu, đi xa;
- `thong_tin_quan` (kịch bản 20): giờ mở cửa, địa chỉ, đặt bàn, lấy từ dữ liệu web;
- `tu_van_chon` (kịch bản 3, 4): hỏi menu, nhờ chọn bánh; câu trả lời chỉ hỏi nhu cầu hay gợi ý mẫu có thẻ, không báo còn bánh;
- `muon_dat` (kịch bản 8): theo mục 3.3.

Chủ đề mới chỉ được tự gửi sau khi đạt bộ đề (mục 3.8) cho chính chủ đề đó. Trước đó các kịch bản này tự gửi ở chế độ Tự động, chờ duyệt ở Duyệt tin quan trọng. `thanh_toan`, `hoi_don`, `con_banh` là chủ đề mới chỉ để xếp loại và ghi lý do, không vào danh sách tự gửi.

Lỗi rơi đơn đã thấy ở 37 hội thoại cũ và cách kịch bản chặn: gửi link rồi im (luôn kèm một câu hỏi đi tiếp), không hỏi ngày nhận (ngày nhận là câu hỏi đầu của kịch bản 8), tin chào quảng cáo lặp (trợ lý không chào lại khi kênh đã chào).

## 4. Điều không đổi

- Không gửi số tài khoản, chỉ QR hay link của đúng đơn.
- Không hứa giảm giá ngoài chương trình đang chạy. Nhóm Giảm giá luôn chờ duyệt.
- Khiếu nại, hoàn tiền, chốt đơn, đổi ngày luôn chờ duyệt.
- Câu tự gửi và thẻ món vẫn đi qua đúng cửa gửi của Sales (`gui_trong_khoa`).

## 5. Rủi ro và cách chặn

| Rủi ro | Chặn |
|---|---|
| Trợ lý bịa vị, thành phần | Chỉ trả lời từ hồ sơ món. Thiếu dữ liệu thì câu hẹn và chuyển Sales. Bộ đề có câu bẫy |
| Trợ lý tự nhận đơn qua đường `muon_dat` | Xét cả yêu cầu, chặn câu có chữ xác nhận ở máy chủ (mục 3.3) |
| Câu mẫu chứa dữ liệu khách | Che tên, số điện thoại, địa chỉ khi lưu. Không chép vào repo (sổ mẫu lỗi loại 15) |
| Tốn tiền AI | Tra món theo chữ, thẻ món thay chữ dài, so giá mô hình trên bộ đề |
| Nới quyền quá sớm | Chỉ nới theo chủ đề, có số liệu 2 tuần, anh bấm duyệt |
| Mùa Noel đông khách | PR 2 tới 5 bật bằng công tắc, mặc định tắt |

## 6. Anh cần quyết

1. Yêu cầu đang xử lý chỉ đóng khi giao xong, huỷ hoặc Sales bấm Đóng; lượt hiển thị mới sau 24 giờ im lặng (em đề xuất)?
2. Cho trợ lý tự trả lời "muốn đặt" bằng câu hỏi thông tin và link đặt trước (em đề xuất có)?
3. Câu hỏi "anh hay chị" được tự gửi cả ở chế độ Duyệt tin quan trọng (em đề xuất có)?
4. Ai duyệt câu mẫu và gợi ý sổ tay: quản lý Sales hay anh?
5. Có nhập 200 hội thoại Pancake cũ (đã che tên, số) để rút câu mẫu không?
6. Có thêm Muse Ember vào ô chọn mô hình để so trên bộ đề không?
7. Bảng 21 kịch bản ở mục 3.10: anh sửa cột "Tự gửi?" chỗ nào?
8. Thứ tự: PR 1 ngay, PR 2 và 3 trước Noel hay sau Noel?

## 7. Kế hoạch PR gộp 2 tới 5 (anh Việt 14/12: gộp 4 PR còn lại làm một)

Anh đã chốt 8 điểm mục 6 (14/12 tối): đóng yêu cầu khi giao, huỷ hay Sales bấm Đóng, lượt hiển thị sau 24 giờ im; `muon_dat` tự trả lời; câu hỏi anh hay chị tự gửi cả ở Duyệt tin quan trọng; quản lý Sales hoặc anh duyệt câu mẫu (một người là đủ); nhập 200 hội thoại Pancake đa dạng; thêm Muse Ember để so; PR 1 làm ngay (#775). Các điểm 1 tới 3 đã có trong #775.

Một PR, nhánh dựng trên #775 (chưa merge), một số phiên bản. Mỗi phần một commit để rà theo phần. Mọi phần mới bật bằng công tắc trong Cài đặt trợ lý, mặc định tắt (mùa Noel).

### 7.1 Hồ sơ món (phần PR 2)
- `ho_so_mon_cho_ai()` một nguồn với thẻ Gửi món (`hop_thu_don._the_tu_item`, `_mon_cho_ai`): tên, giá theo cỡ, nhóm, mô tả web (bỏ HTML), bánh theo mùa (`mua_vu`), link /mon.
- Tra món theo chữ khách (`_tu_rieng_mon` của #775) + món cùng nhóm + bánh mùa đang bán, tối đa 25 món, thay khối 80 món nhồi vào mọi câu.
- Không thêm ô mới cho dị ứng, bảo quản: Marketing viết trong mô tả web như hiện tại. Màn Cài đặt trợ lý hiện "Món trợ lý chưa đủ thông tin" (món đang bán thiếu mô tả) để Marketing điền đúng chỗ.

### 7.2 Văn phong (phần PR 3)
- Doctype mới `Vagabond Cau Mau Tro Ly`: chủ đề, câu (đã che tên, số, địa chỉ), nguồn (Sales gửi, Pancake, Sales sửa), trạng thái Chờ duyệt, Đã duyệt, Bỏ, người duyệt.
- Nút "Lưu làm câu mẫu" trên tin Sales đã gửi. Màn "Câu mẫu trợ lý" (ba hàng chip, chip trạng thái từng dòng) cho quản lý Sales hoặc Giám đốc duyệt.
- Học từ chỗ Sales sửa: tin gửi từ bản trợ lý soạn lưu kèm bản gốc của trợ lý. Mỗi tuần gom chỗ sửa lặp lại thành gợi ý thêm vào sổ tay, duyệt trên cùng màn.
- Đánh giá nhanh trên thẻ bản nháp: Tốt, Chưa tốt kèm chip lý do (sai giá, giọng cứng, thiếu ý, dài quá).
- Nhập 200 hội thoại Pancake: việc nền chạy trên site (khoá Pancake đã có), chọn ĐA DẠNG theo kết quả (chốt đơn, hỏi rồi im, khiếu nại, hỏi vị cỡ, giao và bảo quản, tiếng Anh, công ty, khách sỉ), che dữ liệu trước khi gửi AI, rút câu mẫu về trạng thái Chờ duyệt. Dữ liệu chỉ nằm trên site.
- Sổ tay chia mục (bảng con trong Cài đặt): tiêu đề, nội dung, ngày cập nhật; quá 60 ngày nhắc xem lại. Ô sổ tay cũ thành mục "Chung", không mất chữ.
- Luật giọng và nguyên tắc chung mục 3.10: dùng thông tin đã biết (xưng hô, Sổ địa chỉ khi hội thoại đã nối hồ sơ, đơn cũ), hỏi ngày nhận trước khi tư vấn món, 5 tới 8 câu mẫu cùng chủ đề làm ví dụ.

### 7.3 Bộ đề và mô hình (phần PR 4)
- Bộ đề 60 câu giả trong repo (ý bắt buộc, điều cấm, chủ đề đúng). Nút "Chạy bộ đề" trong Cài đặt trợ lý, việc nền, bảng điểm theo chủ đề và theo mô hình. Không gửi tin cho khách nào.
- Meta Model API: ô khoá mới "Khoá Meta Model API" (Password) trong Cài đặt; tên mô hình bắt đầu bằng `muse-` thì `mo_hinh_ai` gọi địa chỉ của Meta (nhận đúng kiểu Anthropic Messages). Muse Ember chỉ để so trên bộ đề; câu gửi khách giữ mô hình đang chọn tới khi anh đổi.
- Chủ đề mới: `tu_van_chon`, `bao_quan`, `thong_tin_quan` (được phép tự gửi khi qua bộ đề), `thanh_toan`, `hoi_don`, `con_banh` (chỉ xếp loại và ghi lý do). Ô mới "Chủ đề tự gửi thêm" mặc định rỗng; mở chủ đề bằng nút duyệt khi điểm bộ đề đạt.
- Báo cáo tuần: tỉ lệ gửi nguyên văn, sửa, bỏ theo chủ đề; chủ đề trên 90% trong 2 tuần thì đề xuất mở tự gửi, anh hoặc quản lý Sales bấm duyệt.

### 7.4 Còn nhận theo ngày (phần PR 5)
- Đọc số còn nhận theo ngày cùng nguồn với trang đặt bánh (Kiểm bánh, giữ suất đơn web `giu_ton_web`). Khách đã nói ngày thì đưa khối "CÒN NHẬN NGÀY dd/mm" vào tư liệu; trả lời mềm, không giữ chỗ, không chốt. Hết thì gợi ý ngày gần nhất còn nhận và chuyển Sales.
- Ưu đãi đơn đầu web đọc từ một nguồn `don_dau_web` (bật, số giảm, mức tối thiểu); chương trình tắt thì trợ lý không nhắc.
- Kịch bản 3, 4, 6, 14, 21 theo bản anh sửa ở mục 3.10.

### 7.6 Sửa theo góp ý Codex trên kế hoạch (14/12)
- Câu nhắc ưu đãi (kịch bản 3, 4): chữ "giảm" thuộc nhóm Giảm giá, nhóm này luôn chờ duyệt ở mọi chế độ và KHÔNG đổi. Câu trợ lý mời đặt web kèm ưu đãi sẽ chờ Sales bấm Gửi (một chạm). Muốn tự gửi riêng câu ưu đãi đơn đầu web thì anh duyệt một ngoại lệ cụ thể sau.
- Chủ đề mới (tư vấn chọn bánh, bảo quản, thông tin quán, còn bánh) chưa mở thì chờ duyệt ở CẢ chế độ Tự động, không chỉ Duyệt tin quan trọng. Còn bánh không mở được. Có ca kiểm cho cả hai chế độ.

### 7.5 Câu hỏi cho Codex
1. Gộp một PR có quá lớn để rà không, hay rà theo từng commit là đủ?
2. Meta Model API: gọi qua đường Anthropic Messages hay OpenAI Responses để ít rủi ro nhất?
3. Nhập Pancake: chạy việc nền trên site hay đọc từ máy rồi đưa lên? Cách che dữ liệu đủ an toàn?
4. Còn nhận theo ngày: hàm nào của trang đặt bánh là một nguồn đúng cho ngày tương lai?
5. Lưu bản gốc của trợ lý trên tin đã gửi để học chỗ sửa: có rủi ro gì với dữ liệu khách?
