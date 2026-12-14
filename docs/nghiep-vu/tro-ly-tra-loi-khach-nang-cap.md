# Trợ lý trả lời khách: đề xuất nâng cấp (14/12/2026)

Tóm tắt cho anh Việt:

- **Vấn đề:** anh bật chế độ "Duyệt tin quan trọng" và nhắn thử từ Zalo, nhưng trợ lý không tự trả lời câu nào. Khung Gợi ý cho Sales còn hiện tóm tắt của lượt thử cũ. Trợ lý hiện chỉ biết tên và giá món, không biết vị, cỡ, cách bảo quản, và chưa học được cách Sales thật trả lời khách.
- **Việc đề xuất:** chia 5 PR. Một: sửa trợ lý đứng im và gợi ý dính lượt cũ. Hai: cho trợ lý học hồ sơ sản phẩm. Ba: cho trợ lý học văn phong từ câu Sales thật. Bốn: bộ đề thi để chấm trợ lý trước khi nới quyền tự gửi. Năm: trả lời mềm về ngày còn nhận đơn.
- **Kết quả anh sẽ thấy:** khách hỏi vị, giá, cỡ, giờ giao được trả lời trong khoảng 1 phút, giọng giống Sales giỏi nhất của tiệm. Câu "muốn đặt bánh" được trợ lý hỏi tiếp thông tin thay vì nằm chờ. Chốt đơn, đổi ngày, khiếu nại vẫn chờ Sales duyệt.
- **Anh cần quyết:** 6 điểm ở mục 6.

Tài liệu này chỉ là đề xuất, chưa có dòng code nào. Mọi ví dụ hội thoại trong tệp là dữ liệu giả.

## 1. Trợ lý đang học từ đâu (đọc code main v807)

| Nguồn | Hiện có | Thiếu |
|---|---|---|
| Sổ tay Sales | Một ô chữ trong Cài đặt trợ lý, tối đa 30.000 ký tự (`hop_thu_tro_ly.soan`) | Không chia mục, không biết đoạn nào cũ, không ai được nhắc khi thiếu |
| Món và giá | 80 món bán nhiều nhất 30 ngày qua, chỉ tên và giá niêm yết (`_mon_dang_ban`) | Không có vị, cỡ, thành phần, dị ứng, bảo quản, thời gian đặt trước. Bánh mùa mới (ví dụ Panettone) chưa bán nhiều thì không có trong danh sách |
| Hội thoại | 20 tin gần nhất (trợ lý soạn), 40 tin gần nhất (Gợi ý cho Sales) | Không chia lượt hỏi, nên lượt mới bị lẫn với tin thử hay đơn cũ |
| Văn phong | Luật xưng "em", gọi anh/chị, tối đa 4 câu | Không có câu mẫu thật nào của Sales. Không học từ câu Sales sửa lại |
| Còn bánh, ngày nhận | Không có. Luật cứng bắt chuyển Sales | Web đã có số còn nhận theo ngày (Kiểm bánh, `ton_don_web`), trợ lý chưa dùng |

Nguồn mô tả món đã có sẵn trong repo, chỉ chưa nối vào trợ lý: `Item.description`, mô tả trang /mon (`hop_thu_don` dùng cho Gửi món), bánh theo mùa (`mua_vu`), tệp `/llms.txt` (`llms_web.py`).

## 2. Vì sao hôm nay trợ lý không trả lời

1. **"Anh muốn đặt bánh" (13:57):** chờ duyệt là đúng thiết kế, và câu này bị chặn ba lớp. Lớp một: có chữ "đặt bánh" nên vào nhóm Nhận đơn. Lớp hai: chủ đề `dat_don` không nằm trong 4 chủ đề được tự gửi (hỏi giá, hỏi vị, giờ giao, chào hỏi). Lớp ba: luật cứng số 3 bắt trợ lý đặt `can_nguoi`. Tắt công tắc Nhận đơn cũng không đổi được.
2. **"Panettone vị gì" (14:02):** câu hỏi vị, lẽ ra phải tự gửi. Nhưng không có câu soạn nào hiện ra. Gợi ý cho Sales cũng đứng ở "đang đọc" từ 13:57. Cả hai phần dùng chung khoá AI, mô hình và hàng việc nền, nên nghi lỗi chung: gọi AI lỗi, hàng việc nền kẹt, hoặc công tắc tổng tắt. Cần đọc Error Log trên site để biết chắc (chưa đọc được lúc viết).
3. **Tóm tắt cũ:** Gợi ý đọc 40 tin gần nhất của cả hội thoại, gồm cả lượt thử Codex 11/12. Khi đang chờ đọc lại, màn vẫn hiện tóm tắt cũ kèm chữ "đang đọc", và hiện mãi nếu lượt đọc hỏng.
4. **Không có lý do hiển thị:** Sales và quản lý không biết vì sao câu nằm chờ (nhóm quan trọng, chủ đề, kênh tắt tự gửi, ngoài giờ hay lỗi).

## 3. Đề xuất

### 3.1 Lượt hỏi mới (PR 1)

- Ranh giới lượt: đơn gần nhất đã lên, hoặc khách im lặng hơn 24 giờ rồi nhắn lại, hoặc Sales bấm "Bắt đầu lượt mới".
- Trợ lý soạn và Gợi ý chỉ đọc tin trong lượt hiện tại. Thêm một dòng tóm tắt lượt trước (ví dụ "đơn trước: 1 Panettone, giao Quận 3"), không chép cả lượt.
- Khi đang đọc lại, ẩn tóm tắt cũ. Quá 3 phút chưa có kết quả thì hiện "Trợ lý chưa đọc được, Sales làm tay" thay vì "đang đọc" mãi.
- Một hàm duy nhất `luot_hien_hanh(ht)` cho cả trợ lý soạn, Gợi ý và tự điền nháp (sổ mẫu lỗi loại 3).

### 3.2 Hiện lý do và báo lỗi (PR 1)

- Thẻ "Trợ lý soạn sẵn, chờ duyệt" ghi một dòng lý do: "Nhóm Nhận đơn", "Kênh Zalo chưa bật tự gửi", "Ngoài giờ", "Trợ lý không chắc".
- Trợ lý soạn lỗi thì ghi trạng thái lên hội thoại, không im lặng. Lỗi lặp trên 5 lần trong 10 phút thì báo quản lý Sales qua nhóm Zalo, kèm việc cần làm (ví dụ "khoá AI hết hạn, quản trị vào Cài đặt").

### 3.3 Tách "muốn đặt" khỏi "chốt đơn" (PR 1)

- Thêm chủ đề `muon_dat`: khách muốn đặt nhưng chưa nói món, ngày, số lượng. Ở chế độ Duyệt tin quan trọng, trợ lý được tự trả lời bằng câu hỏi thông tin (ngày nhận, giao hay lấy tại quầy, món) và gửi link /dat-truoc hoặc form khách tự điền.
- Chốt đơn, đổi ngày, đổi món, đặt cọc vẫn chờ duyệt như cũ.
- Từ khoá nhóm Nhận đơn sẽ tách: "chốt", "lên đơn", "đặt cọc", "đổi ngày" là chốt. "Muốn đặt", "đặt bánh" chưa kèm món, ngày thì là muốn đặt.

### 3.4 Hồ sơ sản phẩm cho trợ lý (PR 2)

- Một nguồn `ho_so_mon_cho_ai()`: tên, giá theo cỡ, vị chính, thành phần, dị ứng (hạt, gluten, sữa, cồn), cách bảo quản, dùng trong bao lâu, đặt trước bao lâu, ảnh, link /mon. Lấy từ mô tả danh mục, trang /mon và bánh theo mùa. Không gõ tay thêm chỗ nào trong code.
- Không nhồi 80 món vào mọi câu. Trợ lý tra món theo chữ khách nhắc (Panettone, tart chanh) và lấy thêm món cùng nhóm. Bánh đang bán theo mùa luôn có mặt.
- Món thiếu mô tả thì màn Cài đặt trợ lý hiện danh sách "Món trợ lý chưa đủ thông tin" để Marketing điền ở đúng chỗ đang điền mô tả web.
- Trợ lý trích nguồn trong ô `dua_tren` (ví dụ "Hồ sơ món Panettone"), để Sales kiểm nhanh.

### 3.5 Học văn phong từ Sales thật (PR 3)

- **Thư viện câu hay:** trên mỗi tin Sales đã gửi có nút "Lưu làm câu mẫu". Quản lý Sales duyệt. Trợ lý lấy 5 tới 8 câu mẫu cùng chủ đề đưa vào phần ví dụ của lời dặn (học qua ví dụ, không huấn luyện lại mô hình).
- **Học từ chỗ Sales sửa:** Sales sửa câu trợ lý rồi mới gửi thì lưu cặp "trợ lý viết / Sales gửi". Mỗi tuần máy gom các chỗ sửa lặp lại thành gợi ý thêm vào sổ tay, quản lý bấm nhận hay bỏ.
- **Nút đánh giá nhanh:** trên câu trợ lý soạn có "Tốt" và "Chưa tốt" kèm chip lý do (sai giá, giọng cứng, thiếu ý, dài quá).
- **Nhập hội thoại cũ:** chọn 200 hội thoại Pancake chốt được đơn, che tên và số điện thoại, rút thành câu mẫu theo chủ đề. Dữ liệu chỉ nằm trên site, không vào repo.
- **Sổ tay chia mục:** thay một ô chữ dài bằng các mục (giao hàng, thanh toán, bảo quản, quà doanh nghiệp, câu kết). Mỗi mục có ngày cập nhật, mục cũ hơn 60 ngày thì nhắc quản lý xem lại.
- **Luật giọng:** xưng "em", gọi theo cách khách tự xưng, tối đa 4 câu, mở bằng "Dạ", không dùng "mình", tối đa một biểu tượng cảm xúc, câu kết mời khách hành động (gửi link, hỏi ngày nhận).

### 3.6 Bộ đề thi và nới quyền theo chủ đề (PR 4)

- 60 câu hỏi giả, dựa trên dạng hỏi thật (giá, vị, cỡ, giao, dị ứng, khiếu nại, đổi ngày, tiếng Anh), kèm ý bắt buộc phải có và điều cấm (số tài khoản, hứa giảm giá).
- Chạy bộ đề mỗi khi đổi sổ tay hay mô hình, ra bảng điểm theo chủ đề.
- Báo cáo tuần: tỉ lệ câu gửi nguyên văn, sửa, bỏ theo từng chủ đề. Chủ đề nào đạt trên 90% gửi nguyên văn trong 2 tuần thì đề xuất anh cho tự gửi, anh bấm duyệt.

### 3.7 Còn nhận đơn ngày nào (PR 5)

- Trợ lý được đọc số còn nhận theo ngày của web (một nguồn với trang đặt bánh), trả lời mềm: "Dạ hiện web còn nhận Panettone cho ngày 20/12, anh đặt sớm giúp em ạ". Không giữ chỗ, không chốt.
- Ngày đã hết thì gợi ý ngày gần nhất còn nhận và chuyển Sales.

## 4. Điều không đổi

- Không gửi số tài khoản, chỉ QR hay link của đúng đơn.
- Không hứa giảm giá ngoài chương trình đang chạy. Nhóm Giảm giá luôn chờ duyệt.
- Khiếu nại, hoàn tiền, chốt đơn, đổi ngày luôn chờ duyệt.
- Câu tự gửi vẫn đi qua đúng cửa gửi của Sales (`gui_trong_khoa`).

## 5. Rủi ro và cách chặn

| Rủi ro | Chặn |
|---|---|
| Trợ lý bịa vị, thành phần | Chỉ trả lời từ hồ sơ món. Thiếu dữ liệu thì câu hẹn và chuyển Sales. Bộ đề có câu bẫy |
| Câu mẫu chứa dữ liệu khách | Che tên, số điện thoại, địa chỉ khi lưu. Không chép vào repo (sổ mẫu lỗi loại 15) |
| Tốn tiền AI | Tra món theo chữ thay vì nhồi cả danh sách. Giữ trần lượt trong ngày |
| Nới quyền quá sớm | Chỉ nới theo chủ đề, có số liệu 2 tuần, anh bấm duyệt |
| Mùa Noel đông khách | PR 2 tới 5 bật bằng công tắc, mặc định tắt. Bật dần sau khi thử |

## 6. Anh cần quyết

1. Ranh giới lượt hỏi mới: đơn đã lên hoặc im 24 giờ (em đề xuất), hay số giờ khác?
2. Cho trợ lý tự trả lời câu "muốn đặt" bằng câu hỏi thông tin và link đặt trước (em đề xuất có)?
3. Ai duyệt câu mẫu và gợi ý sổ tay: quản lý Sales hay anh?
4. Có nhập 200 hội thoại Pancake cũ (đã che tên, số) để rút câu mẫu không?
5. Ngưỡng nới quyền tự gửi theo chủ đề: 90% gửi nguyên văn trong 2 tuần?
6. Thứ tự làm: PR 1 ngay, PR 2 và 3 trước Noel hay sau Noel?
