# Đề xuất: máy chặn in dư bao bì bánh mùa (30/12/2026)

Tài liệu bàn, chưa có mã. Anh Việt 30/12/2026: các bên đùn đẩy nhau việc in dư hộp Panettone, bên bảo kho đếm thiếu, bên bảo nhiều việc quá lên đơn không kịp đếm; muốn máy giúp triệt để.

## 1. Chuyện đã xảy ra (số làm tròn, đọc từ chứng từ)
- Hộp đặt đầu mùa đã nhiều hơn tổng số bánh bán cả mùa khoảng một phần năm tới một phần tư. Vậy mà gần cuối mùa vẫn đặt thêm hộp. Lô thêm về kho đúng ngày Giáng sinh, tức là sau khi phần lớn đơn đã giao.
- Cup đặt đầu mùa lại ít hơn hộp khoảng một phần ba. Bếp hết cup là thật. Lúc đặt thêm cup thì hộp được đặt kèm.
- Ngày đặt thêm hộp, theo sổ Kho tổng còn khoảng 300 hộp. Đơn đặt thêm không nối phiếu yêu cầu mua, không ghi lý do.
- Kho giữ hộp để bán chưa từng kiểm kê hộp. Gần như chưa bánh nào được nhập dự bán.
- Sổ kho đang ghi hộp còn nhiều gấp vài lần số thật, vì công thức mặc định của Panettone không có dòng hộp nên bán bánh không trừ hộp. Không ai tin số trên máy, và lúc đặt cũng không màn nào hiện số đáng tin.

Kết luận: đếm đúng hơn vẫn chưa đủ. Gốc là (a) từng phần đặt rời, không theo bộ; (b) không ai so số đặt với số bánh còn bán được; (c) không ai hỏi hàng về có kịp mùa không.

## 2. Chỗ hở trong mã (main d9f8d92)
1. `ke_hoach_mua._tinh`: phần mua chỉ trừ tồn Kho tổng 307 (`dong_mua` dùng `ton`, không dùng `ton_tat_ca`). Đúng với nguyên liệu, sai với bao bì: hộp đã chuyển sang Sales bị coi là không có, kế hoạch đòi mua lại.
2. `ke_hoach_mua.nhu_cau_banh`: bao bì tính từ công thức, công thức thiếu dòng hộp thì kế hoạch im lặng, không báo thiếu.
3. `bao_bi.gan_gom`: Gom yêu cầu mua đã biết bộ, số ngày làm, đặt ít nhất, nhưng không biết mùa còn cần bao nhiêu.
4. Đơn mua còn lập được từ Soạn đơn từ báo giá (`bao_gia_mua.luu`) và Desk, không qua Gom yêu cầu mua. In lại mẫu này (`dat_in.in_lai`) mở lại brief in rồi cũng đi tới đơn mua. Nhà in giao dư thì `nhan_du.soan_don` soạn thêm đơn cho phần dư.
5. `ton_toi_thieu` cố ý bỏ bao bì, nên không có ai canh thiếu cup từ sớm.

## 3. Đề xuất: một phép tính, hiện ở mọi chỗ đặt
### 3.1 Phép tính (thuần, một nguồn)
Cho từng phần (cup, hộp, túi, đế) của từng bánh mùa:
- **Cần** = đơn đã nhận chưa giao + đơn MỚI dự kiến còn nhận. Đơn mới = số nhỏ hơn giữa (dự bán cả mùa - đã giao - đơn chờ giao, không âm) và (nhịp đặt x số ngày bán còn lại). Đơn chờ giao đã nằm trong dự bán nên phải trừ ra trước khi cộng. Ví dụ dự bán 100, đã giao 40, chờ giao 30: cần tối đa 60, không phải 90.
- Nhịp đặt lấy số lớn hơn giữa trung bình 3 ngày và 7 ngày, để không thiếu khi mùa đang tăng. Chưa nhập dự bán thì dùng nhịp đặt và nói rõ là ước.
- **Có** = tổng còn lại trong tiệm + đơn mua đang về kịp mùa. Tổng còn lại = đã nhận - đã ra khỏi tiệm theo bánh (bán, tặng, sỉ) - đã báo hỏng. Số này ĐÃ gồm phần đang nằm trên bánh chưa bán, nên không cộng bánh tồn thêm lần nữa. Ví dụ nhận 100, bán 40, còn 20 bánh đóng hộp: có 60, không phải 80.
- **Thiếu** = Cần - Có, không âm.
- **Kịp mùa**: ngày về dự kiến = hôm nay + số ngày làm (ô đã khai, hoặc lần giao thật lâu nhất, `bao_bi.lich_giao`). Phần cần SAU ngày về mới được tính cho lô mới. Về sau ngày bán cuối thì số nên đặt là 0.
- **Theo bộ**: số bánh đóng được = phần ít nhất của bộ. Thiếu cup thì chỉ đề nghị cup, không kéo hộp theo.

Không lấy thẳng tồn sổ khi công thức thiếu dòng bao bì. Có lần đếm thì mốc = phần rời đếm được + phần trên bánh chưa bán đếm được (hai ô riêng), rồi cộng trừ chứng từ sau mốc; không cộng thêm số bánh tồn.

### 3.2 Hiện ở đâu (không màn mới)
Thẻ món ở Gom yêu cầu mua, bước kiểm của Soạn đơn từ báo giá, In lại mẫu này, và lời nhắc khi xác nhận đơn mua. Mọi đường đều qua hook của Purchase Order nên phép tính và vết lưu đặt ở đó một lần. Nhận dư từ nhà in thì cũng hiện câu này trước khi nhận. Cùng một câu, ví dụ: "Nên đặt 0. Đã nhận 500, đã bán 420, còn khoảng 80, đơn chờ giao 5. Đặt hôm nay thì 25/12 mới về." Ô số mua điền sẵn số máy tính.

### 3.3 Đếm một lần, đúng lúc
Có người xin mua bao bì mùa thì máy tự mở một phiếu kiểm kê vài mã đó, ở đúng kho đang giữ, giao người đang trong ca của bộ phận giữ (`vgb_bb_giu`). Không hiện số máy khi đếm. Hai ô: phần rời, và phần đang đựng bánh chưa bán. Phiếu này không khoá nhập, xuất như phiếu lập tay (khoá giữa ngày lễ là chặn bán hàng), theo cách `la_phieu_dem_hang_ngay` đang làm. Số đếm dùng ngay cho phép tính; ghi sổ vẫn do người có quyền. Bộ phận xin không phải tự đếm, Kho không phải đếm cả kho giữa ngày lễ.

### 3.4 Không còn chỗ đùn đẩy
Trên đơn mua lưu lại bản tính tại lúc đặt: máy nói bao nhiêu, ai đếm được bao nhiêu lúc mấy giờ, ai chọn đặt bao nhiêu, lý do nếu đặt vượt.

### 3.5 Đặt vượt số máy tính: cần anh Việt chọn
- A. Chỉ nhắc, chọn lý do rồi đặt được.
- B. Vượt thì đơn chờ Giám đốc duyệt một chạm. Chỉ áp cho bao bì bánh mùa, không áp nguyên liệu.
Luật chung là không dựng thêm chỗ chặn, nên B phải do anh chọn.

### 3.6 Công thức
Máy tìm bánh mùa có công thức thiếu phần bao bì (bánh bán mà cup, hộp không trừ), đề xuất bản công thức mới có đủ dòng. Người có quyền công thức duyệt vì đổi giá vốn. Chỉ áp từ ngày duyệt, không sửa phiếu cũ. Bao bì trong công thức bánh thành phẩm đúng QT-32, kho trừ theo QT-41.

### 3.7 Mùa sau
- Kế hoạch mua hàng đếm bao bì ở mọi kho, xếp theo bộ, bánh thiếu dòng bao bì thì báo đỏ.
- Hộp không in năm thì tồn được mang sang mùa sau và trừ vào số đặt đầu mùa.
- Đặt đợt đầu ít hơn dự bán, máy nhắc ngày cuối còn kịp đặt đợt hai (ngày bán cuối - số ngày làm) kèm số nên đặt.

## 4. Áp cho hộp Tết
Hộp Tết đã đặt đủ một lô. Phép tính này trả lời đúng một câu trước đầu tháng 1: có in thêm không, và ngày cuối còn kịp đặt là ngày nào.

## 5. Thứ tự
- Đợt 1: 3.1, 3.2, 3.3, 3.4, 3.5 và sửa chỗ hở 1, 2.
- Đợt 2: 3.6 soạn sẵn công thức thiếu; 3.7.
Phụ thuộc #1253 (đếm bánh mùa) cho số bánh chưa bán. Không đếm bánh lần hai.

## 6. Kết quả bàn với Codex (30/12/2026)
- Codex chỉ hai chỗ đếm hai lần: đơn chờ giao trong nhu cầu, và hộp đang đựng bánh trong số đang có. Cả hai đúng, đã sửa ở 3.1 và 3.3.
- Đối chiếu lại với mã sau vòng đó: thêm đường nhận dư từ nhà in, gom phép tính về hook đơn mua, phiếu đếm không khoá nhập xuất.
- Đơn huỷ không tính vào nhu cầu; đơn quá hẹn chưa giao vẫn tính là chờ giao. Một hộp dùng cho nhiều bánh thì cộng nhu cầu của các bánh rồi mới trừ số đang có.
