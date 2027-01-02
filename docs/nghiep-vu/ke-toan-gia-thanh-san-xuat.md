# Kế toán giá thành sản xuất: cách làm và bẫy đã gặp

Dùng cho người hoặc máy làm việc của Kế toán giá thành: công thức, mã hàng, giá vốn, sản xuất, kiểm kê, hao hụt, giá thành tháng, giá bán và giá sỉ. Bản 31/12/2026. Ví dụ trong tệp là số giả.

Định khoản ngoài phần giá thành theo skill kế toán trưởng. Luật nghiệp vụ gốc ở [quy-tac-da-chot.md](quy-tac-da-chot.md); hai nơi khác nhau thì theo lời mới hơn của giám đốc hoặc kế toán trưởng và báo chỗ lệch.

## 1. Luật đứng đầu: chưa kiểm thì chưa phải "giá thật"

Từng có một bánh báo ba giá trong một buổi chiều: giá mẻ cũ, rồi giá công thức gọi là "giá thật", rồi mới thấy công thức ghi dư một nguyên liệu đắt. Vì vậy:

1. Không dùng chữ "giá thật", "chính xác", "đã đúng" khi chưa qua đủ mục 3.
2. Mỗi con số đi kèm tên loại giá (mục 2), ngày, công thức bản nào, gồm và chưa gồm gì.
3. Còn một dòng nghi ngờ thì báo là "tạm tính, chờ xác nhận dòng X", kèm khoảng giá hai trường hợp. Không gửi số đó cho bộ phận khác, không đổi giá bán theo nó.
4. Thấy số vô lý thì truy nguyên nhân trước, báo một lần, đừng báo từng số mới tìm ra.
5. Đã báo sai thì sửa một lần: số cũ, số mới, sai vì đâu, còn gì chưa chắc.
6. Phần nào là suy luận thì nói là suy luận. Không đọc được thì nói chưa kiểm được, không coi là 0 hay "không có lỗi".

## 2. Bốn loại giá, không được lẫn

| Loại | Lấy ở đâu | Trả lời câu gì | Không nói được gì |
|---|---|---|---|
| Giá theo công thức hiện hành | Màn Giá vốn tạm tính: cộng dồn qua mọi tầng công thức con | Làm theo công thức hôm nay thì nguyên liệu hết bao nhiêu | Bếp có làm đúng công thức không |
| Giá mẻ gần nhất, giá tồn kho | Phiếu sản xuất, sổ kho | Bánh đang nằm kho được ghi giá nào | Công thức mới. Mẻ cũ có thể thiếu dòng |
| Chi phí ghi trên công thức | Tổng chi phí trên BOM, Danh mục công thức, bản xuất Excel | Chỉ để xem nhanh | Dòng thân bánh giữ tồn lấy giá kho của mẻ cũ, nên không dùng làm giá công thức mới |
| Giá thành kế toán | Sổ cái sau khi tập hợp và kết chuyển cuối kỳ | Lãi gộp, tồn thành phẩm trên báo cáo | Chưa chốt kỳ thì chưa có |

Lưu ý khi đọc màn Giá vốn tạm tính (`vagabond/gia_von_tam.py`):

- Dòng con trỏ một bản công thức còn bật thì máy giữ bản đó, dù không phải mặc định. Trỏ nhầm bản cũ là giá cũ.
- Dòng con trống bản công thức thì máy lấy bản mặc định của mã.
- Nguyên liệu lá: bình quân các kho đang có tồn, rồi giá trên mã, rồi bảng giá mua. Không có thì báo Thiếu giá, khi đó tổng chưa dùng được.
- Mã có từ hai công thức đang bật mà không bản nào mặc định thì máy không tính.
- Máy cộng mọi dòng có trong công thức. Sổ tay ghi giá "chưa gồm bao bì", nhưng công thức có dòng hộp, đế thì đã gồm. Luôn mở các dòng ra xem trước khi nói gồm hay chưa.
- Chưa gồm công, chi phí chung. Hao hụt chỉ có phần đã nằm trong định lượng hoặc sản lượng của công thức.

## 3. Bảng kiểm trước khi báo một giá vốn

Làm đủ từng dòng. Dòng nào không làm được thì ghi rõ trong câu trả lời.

1. **Đúng mã, đúng cỡ, đúng bản.** Mã đang bán, size, công thức mặc định, ngày hiệu lực. Mọi dòng con trỏ đúng bản hiện hành.
2. **Đủ dòng.** Có thân bánh, kem, trang trí, bao bì theo đúng loại bánh. Bánh ổ bán mang đi mà công thức chưa có hộp và đế thì con số đó chưa phải giá vốn bánh: báo riêng "ruột bánh" và "ruột bánh cộng hộp, đế". Dòng nào không có số lượng?
3. **Khối lượng khớp.** Cộng gram các phần trong một bánh rồi so với khối lượng bánh. Một mẻ ra không được nhiều hơn tổng nguyên liệu cho vào (trừ món ngậm nước khi nấu, phải có giải thích).
4. **Sản lượng mẻ.** "Một mẻ ra được" là phần dùng được sau hao, do cân thật hay do cộng lại? Ô cân thật bỏ trống nghĩa là số tính, không phải bằng chứng.
5. **Hao chỉ tính một lần.** Hao nằm ở định lượng bánh cha, hay ở sản lượng mẻ, hay ở phần trăm hao. Đã có ở một chỗ thì không thêm ở chỗ khác.
6. **Đơn vị và quy đổi.** Từng dòng theo gram hoặc cái. Mở quy đổi của mã: một thùng, lon, hũ, can bằng bao nhiêu gram. Đối chiếu nhãn hàng hoặc hoá đơn, không tin tên mã.
7. **Giá từng nguyên liệu.** Có giá bằng 0, giá tròn trịa, giá lệch từ 3 lần giữa các kho, giá lệch trên 30 phần trăm so lần mua trước không? Quy về đồng một kg rồi tự hỏi có hợp lý không.
8. **Dòng chiếm tiền nhiều nhất.** Xếp dòng theo thành tiền. Một nguyên liệu phụ (vani, saffron, hạt, màu, rượu) chiếm phần lớn giá thì hỏi lại bếp định lượng trước khi báo.
9. **So với mẻ thật.** Mở phiếu sản xuất gần nhất, so từng dòng với công thức: thiếu dòng, thừa dòng, mã thay thế, số lượng khác. Chênh giá phải giải thích được bằng tên dòng và số tiền.
10. **So với món cùng họ.** Cùng size, cùng nhóm mà lệch trên 30 phần trăm thì phải có lý do.
11. **Phạm vi.** Ghi rõ: nguyên liệu, bao bì, công, chi phí chung, hao, thuế GTGT.

Đạt cả 11 dòng thì gọi là "giá theo công thức, đã kiểm". Gọi "giá thực tế" chỉ khi có thêm cân mẻ thật và phiếu sản xuất khớp.

**Khuôn trả lời:** `[Tên bánh, size]: [số] đ một [bánh], [loại giá], công thức [bản] ngày [ngày]. Gồm [..], chưa gồm [..]. Đã kiểm [..]. Còn chờ [..], nếu [..] thì giá là [..].`

## 4. Ai quyết việc gì

| Việc | Soạn, soát | Quyết |
|---|---|---|
| Định lượng, cách làm, sản lượng mẻ | Kế toán giá thành soạn và soát | Bếp trưởng xác nhận; giám đốc cho ghi khi sửa hàng loạt |
| Hệ số giá, giá bán, giá sỉ | Kế toán giá thành soát vốn | Giám đốc; món mới thì người đề xuất chốt giá |
| Bút toán, tài khoản, chốt giá thành tháng | Kế toán giá thành lập đề nghị | Kế toán trưởng |
| Tạo mã, gộp mã, tắt mã | Máy cấp mã, kế toán duyệt | Giám đốc duyệt danh sách khi gộp hoặc tắt |
| Phiếu Đếm hôm nay | Máy lập, bếp và kho đếm | Tự vào sổ |
| Kiểm kê cả kho, cuối tháng | Kế toán giá thành soát | Kế toán trưởng |

Tự truy trước, hỏi sau: chứng từ, sổ kho, người lập, mẻ cũ, hoá đơn đều đọc được trên hệ thống. Chỉ hỏi bếp số phải cân, phải đếm tận tay; gom một lần, đúng người đang giữ việc.

Trợ lý AI được đọc, tính, đối chiếu, soạn sẵn. Ghi lên hệ thống chỉ khi giám đốc cho đúng việc đó. Không tự ghi sổ kế toán, không sửa chứng từ quá khứ đã ghi sổ: thấy sai thì liệt kê kèm số tiền ảnh hưởng. Không đưa giá vốn, công thức cho bộ phận bán hàng, quán sỉ hay lên repo công khai.

## 5. Mã hàng

- Một bản chất một mã. Khác hãng, khác quy cách đóng gói không tách mã; hãng và quy cách ghi ở mô tả, quy đổi.
- Trước khi tạo: tìm theo tên, tên tiếng Anh, thành phần, mã đã tắt. Có rồi thì dùng lại.
- Máy cấp số mã, không gõ tay. Món nhiều size: tên mỗi mã phải có chữ "size".
- Tên bán thành phẩm: "Tên Anh hoặc Pháp, tên Việt (ghi chú)".
- Kho tổng nguyên vật liệu chỉ giữ hàng mua vào.
- Tắt hoặc gộp mã: kiểm tồn mọi kho, đơn và phiếu còn mở, công thức cha đang dùng, bảng giá, trang web, đơn sỉ. Tắt được bật lại được, không xoá.
- Mã thay thế: khai trên cặp mã, có tỷ lệ quy đổi. A thay B và B thay C không có nghĩa A thay được C.

## 6. Công thức (BOM)

### Được ghi gì
- Chỉ nguyên liệu và bán thành phẩm. Bao bì chỉ ở công thức bánh thành phẩm. Ngoại lệ: hộp bánh theo mùa ghi được đúng các bánh con đã khai ở định mức hộp. Không ghi dụng cụ, tài sản, dịch vụ, văn phòng phẩm.
- Bao bì trừ ở kho bếp nếu còn tồn, không thì trừ ở kho nhận bánh.
- Mỗi cái hộp chỉ đi một đường. Hộp, đế luôn theo bánh thì nằm trong công thức. Túi, hộp giao thêm lúc bán thì khai ở Xuất kho phục vụ bán hàng. Xem "Hộp bánh đi đường nào" ở mục 11.

### Cách ghi số
- Gram hoặc cái, không ghi ML. Chất lỏng cũng cân gram.
- Định lượng là số cân lúc lấy ra dùng. "Một mẻ ra được" là phần dùng được sau khi nấu, nướng, cắt.
- Cân ba mẻ lấy trung bình. Một mẻ thì ghi rõ là một mẻ.
- Trái cây ghi nguyên trái thì hao sơ chế nằm trong sản lượng; ghi thịt quả thì phải có bước sơ chế với tỷ lệ thu. Không trộn hai cách.
- Màu trang trí không cân được: ghi đại diện 0,01 g một bánh.
- Một mã xuất hiện hai lần thì gộp thành một dòng.
- Bán thành phẩm nước dùng khối lượng sau nấu.

### Nhiều tầng và giữ tồn
- Phần rời tay thợ thành gói, khay riêng, sang kho hoặc ca khác thì giữ tồn: dòng ở công thức cha đánh dấu không bung và để trống bản công thức. Sai chỗ này là trừ nguyên liệu hai lần: một lần khi nấu, một lần khi làm bánh.
- Phần làm ra dùng luôn trong cùng lượt thì để bung ra nguyên liệu, giữ bản công thức ở dòng.
- Món pha tại quầy: bung thẳng ra nguyên liệu ở kho quầy; phần nấu sẵn từ bếp chuyển ra thì trừ bán thành phẩm.
- Cắt miếng, bán lẻ từ bánh ổ là công thức riêng, không đặt làm mặc định của bánh ổ.

### Ra phiên bản mới
1. Đọc lại công thức mặc định ngay trước khi ghi, vì người khác có thể vừa sửa.
2. Dùng nút "Điều chỉnh (ra phiên bản mới)". Không sửa thẳng bản đã nộp, không chèn tay: nút này đặt mặc định, tắt bản cũ và nối lại công thức cha.
3. Đọc lại sau khi ghi: bản mới là mặc định; từng dòng, sản lượng, đơn vị đúng; dấu không bung còn nguyên; không công thức cha đang bật nào còn trỏ bản cũ.
4. Chờ máy tính lại công thức cha vài phút rồi mới đọc giá.
5. Lệnh sản xuất đang mở vẫn theo bản cũ: liệt kê và hỏi có lập lại không.
6. Ghi nhật ký sửa công thức: ngày, mã, bản cũ sang bản mới, dòng nào đổi từ bao nhiêu thành bao nhiêu, căn cứ (phiếu cân, người xác nhận), ai cho ghi. Nhật ký có định lượng thật nên giữ ở skill nội bộ, không chép vào repo công khai.
7. Nhắn Zalo các bên liên quan: bếp đang làm món đó (món nào, đổi gì, từ mẻ nào; không nêu giá vốn), kế toán kho và giá thành (kèm mã bản công thức). Đổi dòng hộp, đế thì báo thêm người lập phiếu Xuất kho phục vụ bán hàng. Chưa ghi nhật ký và chưa nhắn thì chưa xong việc (giám đốc chốt 01/01/2027).

### Soát phiếu bếp
Hỏi gọn một lần, theo từng món: mã nào; cân trước hay sau nướng; thịt quả hay cả trái; một mẻ ra bao nhiêu; dùng cho bánh nào, mỗi bánh bao nhiêu gram; đây là công thức dùng luôn hay tạm tới khi hết nguyên liệu cũ. Đủ số mới xin ghi, gom một lần.

## 7. Món mới và phiếu đề xuất

1. Nhận phiếu ở Việc cần làm. Thiếu số thì Hỏi lại bếp, giá sai thì Trả lại; kế toán không sửa giá của người đề xuất.
2. Kiểm trùng mã. Chọn vào mã nào, cấp nào. Nhiều size là một phiếu, mỗi size một mã, một giá.
3. Tạo mã và công thức, chạy bảng kiểm mục 3.
4. Bán được hôm nào thì hôm đó phải có công thức. Món bán không có công thức không tự hiện ở danh sách "chưa trừ kho", nên hằng tuần lọc riêng món có bán mà chưa có công thức.
5. Món thử chưa có mã: dùng Phiếu tính giá thử, không tạo mã hay công thức giả.

## 8. Mua hàng, giá nhập, quy đổi

- Hàng về lấy giá đơn mua. Hoá đơn về khác giá thì máy chỉnh giá vốn và tính lại các lần xuất. Không gõ đè giá bằng tay.
- Phiếu nhập giá 0 là chưa có giá, không phải hàng miễn phí. Báo thu mua ngay.
- Phí giao hàng mua về cộng vào giá gốc hàng tồn kho.
- Quy đổi sai thì sửa ở mã cho lần sau. Phiếu cũ giữ tỷ lệ riêng của nó: tính ảnh hưởng rồi liệt kê, không sửa phiếu.
- Dấu hiệu sai quy đổi: giá một gram lệch 10, 100, 1.000 lần; tồn kho lớn vô lý; tên ghi một cỡ, quy đổi một cỡ; một can hoặc thùng bằng đúng 1 đơn vị nhỏ.
- Sửa quy đổi trước, ghi kiểm kê sau. Làm ngược sẽ sinh giá trị ảo rất lớn.

## 9. Sản xuất, trừ kho, chuyển kho

- Bếp ghi mẻ, phiếu sản xuất trừ nguyên liệu theo công thức và nhập thành phẩm. Hàng đi giữa các kho phải có phiếu chuyển ngay trong ngày.
- Máy tự ghi phần còn thiếu lúc 23:35, chỉ khi ô "Máy tự ghi sản xuất từ ngày" trong Cài đặt đã có ngày và ngày đó đã tới; ô trống là tắt. Kế hoạch bật là 01/01/2027: đọc ô này và nhật ký đêm trước rồi mới tin là máy đã ghi. Sáng sau đọc bảng lý do chưa ghi: chưa đủ nguyên liệu, bánh nằm kho khác, còn lệnh mở, chưa rõ trước hay sau khi đếm, chưa có công thức. Không chạy bù cho ngày trước 01/01/2027: đây là luật giám đốc chốt, tách khỏi ngày bật máy.
- Phiếu máy ghi là theo công thức, không phải số cân. Với phiếu bếp hoàn tất, hai ô kế hoạch và thực tế bằng nhau chưa chứng minh bếp không cân: so số nhập kho với số trên lệnh. Không dùng nó để kết luận bếp làm đúng định lượng. Chỉ kiểm kê mới đo được hao.
- Hoá đơn thiếu hàng vẫn ghi doanh thu, đánh dấu chưa trừ kho, máy trừ bù khi có hàng. Không chặn bán, ghi sổ hay xuất hoá đơn.
- Hoá đơn sỉ trừ kho theo kho của từng dòng. Một dòng thiếu hàng ở kho nào thì phần trừ bù cũng phải ở đúng kho đó: soát kho từng dòng, không chỉ kho chung của hoá đơn.
- Trước khi lập lệnh bù: xem đã đếm kho chưa. Đếm xong rồi mới bù cho lúc trước khi đếm là trừ hai lần.
- Phiếu ghi lùi ngày: tồn và lô xét theo ngày ghi sổ, không theo hôm nay.
- Bếp xin từ kho tổng theo nguyên chai, nguyên bao; kho giao bao nhiêu ghi bấy nhiêu, không ghi phần lẻ công thức cần.
- Không lập phiếu gộp cuối tháng cho món đã trừ từng ly.
- Bao bì, bán thành phẩm khai ở Xuất kho phục vụ bán hàng chỉ cho phần chưa được công thức trừ.
- Thử công thức cho bếp, chụp ảnh, mời khách, hàng tặng, xuất huỷ đều có phiếu riêng, đúng lý do, có ảnh khi huỷ.

## 10. Kiểm kê và hao hụt

- Người đếm không được thấy tồn sổ. Đếm 0 là số 0, bỏ trống là chưa đếm.
- Phiếu Đếm hôm nay tự vào sổ theo đúng giờ chốt đếm. Ghi không được thì phiếu giữ "Chờ duyệt" kèm lý do: xem mỗi ngày. Phiếu lập tay do kế toán ghi, theo đúng giờ đếm: đặt lại ngày giờ khi ghi trễ, nếu không sẽ cộng trùng với phiếu chuyển sau đó.
- Phiếu kiểm kê đang mở khoá nhập xuất đúng mã, đúng kho. Xử xong sớm.
- Thiếu ghi Nợ 1381, thừa ghi Có 3381, không bù trừ. App chỉ tự chia hai tài khoản cho phiếu Đếm hôm nay. Phiếu lập tay dùng một tài khoản chênh lệch cho cả hai chiều: phiếu có cả thiếu lẫn thừa thì dừng, đưa kế toán trưởng chọn cách ghi trước khi ghi sổ; chốt tháng phải đọc lại bút toán của các phiếu này.
- Đếm sai mà đã ghi sổ thì đếm lại bằng phiếu mới, không sửa phiếu cũ.
- Giá kiểm kê lấy theo thời điểm phiếu, không lấy giá hôm nay cho ngày cũ. Không có giá tới mốc đó thì kế toán nhập giá đã xác minh.
- Muốn biết bếp đã đếm món nào thì đọc phiếu kiểm kê. Phiếu điều chỉnh tồn bỏ các món khớp sổ nên không đủ dòng.

Khi thấy thiếu lớn, tìm theo thứ tự: đơn vị hoặc quy đổi; đếm nhầm gói thành gram; dùng mà chưa ghi sản xuất; món bán chưa có công thức; chưa lập phiếu chuyển; huỷ chưa khai; mã thay thế; công thức sai; sau cùng mới tới hao thật hoặc mất.

- Lượng đáng ra dùng = sản lượng thật × định mức.
- Lượng thực dùng = tồn đầu + nhập + chuyển vào - chuyển ra - huỷ và xuất dùng khác - tồn cuối đếm được.
- Chênh lượng × giá là tiền chênh. Tách phần do lượng và phần do giá.
- Báo cáo hao hụt hết dòng cảnh báo chưa có nghĩa là đủ dữ liệu. Nói rõ tỷ lệ món có công thức, kho đã đếm, hoá đơn chưa trừ.

## 11. Giá thành kế toán

### Luồng tài khoản đang dùng
| Việc | Nợ | Có |
|---|---|---|
| Xuất nguyên liệu cho sản xuất | 621 theo bếp | 152 |
| Nhập thành phẩm | 1551 | 154 |
| Cuối kỳ kết chuyển, kế toán ghi tay | 154 | 621 (622, 627 nếu đã chốt phân bổ) |
| Bán bánh | 632 | 1551 |
| Bán món pha tại quầy | 632 | Kho quầy |
| Xuất huỷ | 6328 | Kho |
| Thử công thức cho bếp | 6278 | Kho |
| Chào khách, làm mẫu | 6418 | Kho |
| Hàng tặng không kèm mua | 64181 | Kho |
| Kiểm kê thiếu | 1381 | Kho |
| Kiểm kê thừa | Kho | 3381 |

Bảng này là luật. App đi đúng bảng hay không còn tuỳ ngày bật hạch toán kho trong Cài đặt và loại phiếu, nên chốt tháng đọc bút toán thật, không suy từ bảng. Xuất huỷ không chuyển sang 811 (kế toán trưởng chốt 29/12/2026).

### Hộp bánh đi đường nào
| Trường hợp | Đường trừ kho | Tài khoản |
|---|---|---|
| Hộp, đế là một phần của bánh nhập kho | Dòng trong công thức | 621, qua 154, 1551, bán thì vào 632 |
| Túi, hộp, ruy băng đưa thêm lúc bán | Xuất kho phục vụ bán hàng | 6412 |

- Căn cứ: 621 là vật liệu dùng trực tiếp làm ra sản phẩm; 6412 là vật liệu đóng gói khi giữ gìn, tiêu thụ. Ranh giới là bánh nhập kho đã gồm hộp hay chưa. Hộp nằm trong công thức là luật QT-41. Hộp thật ra mới đóng lúc giao thì cách ghi này cần kế toán trưởng xác nhận (mục 16).
- Màn Xuất kho phục vụ bán hàng lấy tồn sổ trừ số đếm còn lại. Hộp vừa có trong công thức vừa đưa thêm lúc bán thì số chênh là phần đưa thêm, chỉ khi mọi mẻ đã ghi sổ trước lúc đếm. Mẻ chưa ghi mà đã khai ở màn này thì lúc ghi mẻ hộp bị trừ lần hai.
- Hộp trừ lúc ghi mẻ nhưng bánh chưa đóng hộp thì đếm hộp sẽ thừa so với sổ, gần bằng số bánh còn tồn. Giải thích phần này trước, chưa ghi thừa kiểm kê.
- Huỷ bánh mà hộp còn dùng được: giá vốn bánh huỷ đang gồm cả hộp. Ghi rõ số hộp thu lại để kế toán xử, không lặng lẽ cất hộp lên kệ.
- Ngày đổi từ 6412 sang công thức: giá vốn tăng, chi phí bán hàng giảm. So lãi gộp với tháng trước phải nói rõ phần do đổi cách ghi. Không ghi lại kỳ cũ.

### Công thức tính
- Giá thành sản xuất trong kỳ = dở dang đầu kỳ + chi phí phát sinh trong kỳ - dở dang cuối kỳ - phế liệu thu hồi - phần vượt mức bình thường.
- Giá thành đơn vị = giá thành của mã / số lượng đạt nhập kho.
- Phân bổ một khoản chung = khoản đó × tiêu thức của mã / tổng tiêu thức.
- Nhiều size trong một lượt: quy về size chuẩn bằng hệ số, chia chi phí cho tổng số quy đổi.
- Dở dang theo nguyên liệu: chỉ tính nguyên liệu đã dùng. Dùng được khi nguyên liệu chiếm phần lớn giá và lượng dở cuối kỳ nhỏ. Bán thành phẩm đã nhập kho là hàng tồn, không tính lại vào dở dang.

### Nguyên tắc chuẩn mực số 02, hàng tồn kho
- Giá gốc gồm chi phí mua và chi phí chế biến: nguyên liệu, nhân công trực tiếp, chi phí sản xuất chung.
- Chi phí chung cố định phân bổ theo công suất bình thường; tháng làm ít thì phần không phân bổ ghi vào chi phí trong kỳ, không dồn vào giá bánh. Chi phí chung biến đổi phân bổ hết theo thực tế.
- Nguyên liệu, công, hao vượt mức bình thường không vào giá gốc.
- Chi phí bán hàng, quản lý không vào giá thành.
- Nhiều sản phẩm ra từ một lượt mà không tách được chi phí thì phân bổ theo một tiêu thức dùng đều các kỳ. Phụ phẩm bán hay dùng lại được thì tính theo giá trị thuần và trừ khỏi giá thành món chính.
- Thông tư 99/2025: nguyên liệu, công vượt mức bình thường và chi phí chung cố định không phân bổ ghi thẳng Nợ 632 trong kỳ, không qua 154. Hao hụt, mất mát đã có quyết định xử lý cũng vào 632, sau khi trừ phần bắt bồi thường.

### Thuế và hồ sơ
Đọc ngày 01/01/2027. Đây là chỗ cơ quan thuế hỏi: thiếu giấy thì chi phí bị loại dù bút toán đúng. Kế toán giá thành gom hồ sơ, kế toán trưởng quyết cách kê khai.

| Việc | Thuế thu nhập doanh nghiệp | Thuế GTGT và hoá đơn | Hồ sơ phải có |
|---|---|---|---|
| Huỷ bánh, nguyên liệu hỏng, hết hạn | Được trừ theo giá vốn, trừ phần đã lập dự phòng [1] | Đầu vào được khấu trừ khi tổn thất không được bồi thường và có hồ sơ [3]. Quy định không gọi tên hàng hết hạn: xem mục 16. Huỷ bỏ thì không phải bán hàng; bán phế liệu thì lập hoá đơn | Quyết định huỷ; biên bản kiểm kê ghi nguyên nhân, chủng loại, số lượng, giá trị, cách xử lý, có người đại diện pháp luật xác nhận; quyết định lập hội đồng; quyết định xử lý của hội đồng [2] |
| Huỷ phế liệu, phế phẩm phát sinh trong sản xuất | Được trừ [1] | Như trên | Biên bản xác định việc huỷ, có người đại diện pháp luật xác nhận [2] |
| Tổn thất do thiên tai, dịch bệnh, bất khả kháng | Phần không được bồi thường được trừ | Như trên | Biên bản kiểm kê ghi giá trị, nguyên nhân, trách nhiệm; bảng nhập xuất tồn; hồ sơ bảo hiểm, bồi thường nếu có [2] |
| Hao trong mức bình thường | Nằm trong giá thành | Hao hụt tự nhiên được khấu trừ. Pháp luật có định mức cho mặt hàng đó thì phần vượt không được khấu trừ [3] | Công thức đã duyệt, phiếu cân mẻ, bảng so thực dùng với định mức |
| Hao vượt mức, kiểm kê thiếu chưa rõ nguyên nhân | Chưa coi là được trừ cho tới khi đủ biên bản, nguyên nhân, trách nhiệm. Gắn cờ loại trừ | Chưa chốt, xem mục 16 | Biên bản xử lý kiểm kê đủ chữ ký |
| Hàng tặng, hàng mẫu, khuyến mại; tiêu dùng nội bộ không phục vụ sản xuất, kinh doanh | Theo đúng mục đích và chứng từ | Phải lập hoá đơn [4]. Tặng, tiêu dùng nội bộ tính thuế theo giá hàng cùng loại; khuyến mại đúng luật thương mại thì giá tính thuế bằng 0. Đầu vào của hàng tặng, khuyến mại được khấu trừ [3] | Phiếu xuất có mã lý do, người duyệt; chương trình khuyến mại |
| Hàng của tiệm xuất dùng phục vụ sản xuất, kinh doanh (ví dụ thử công thức) | Theo đúng mục đích và chứng từ | Được loại khỏi tiêu dùng nội bộ: không tính thuế đầu ra, không phải lập hoá đơn [3] [4] | Phiếu xuất ghi rõ mục đích, món, người dùng, người duyệt |
| Chuyển kho, xuất nguyên liệu, bán thành phẩm để làm tiếp | Chưa phát sinh chi phí được trừ riêng | Không tính thuế, không lập hoá đơn khi trong cùng cơ sở kinh doanh [3] [4] | Phiếu chuyển kho, phiếu sản xuất |

- Xếp mục đích trước, rồi mới quyết hoá đơn: phục vụ sản xuất, kinh doanh; cho khách; hay cho cá nhân dùng. Phiếu không ghi mục đích thì hỏi người lập, không tự lập hoá đơn cũng không tự bỏ qua.
- Ảnh và phiếu xuất huỷ trên app là chứng cứ kèm theo, chưa thay được bộ hồ sơ ở dòng đầu.
- Giá nhập kho là giá trước thuế khi thuế đầu vào được khấu trừ. Khoản không được khấu trừ thì hỏi kế toán trưởng đưa vào giá gốc hay chi phí, không tự cộng.
- Trả không dùng tiền mặt, ngưỡng 5 triệu đồng: xét từng lần mua, và cộng các lần mua cùng một người bán trong cùng một ngày. Tổng ngày từ 5 triệu mà trả tiền mặt thì hai điều kiện xét riêng đều hỏng: chi phí không được trừ (thuế thu nhập) [1] và thuế đầu vào không được khấu trừ (GTGT, Điều 26 khoản 3) [3]. Vì vậy soát tổng mua theo nhà cung cấp, theo ngày, không chỉ nhìn từng hoá đơn.
- Định mức trong công thức là căn cứ giải trình với cơ quan thuế. Vì vậy mỗi lần đổi phải còn bản cũ, ngày, căn cứ và người duyệt; không sửa lùi định mức cho khớp số đã dùng.
- Chi phí bị loại khi tính thuế vẫn ghi sổ đúng bản chất. Không đổi tài khoản để được trừ.

Nguồn và mức đã đọc:
- Chuẩn mực số 02: [bản chép toàn văn Quyết định 149/2001/QĐ-BTC](https://luatminhkhue.vn/van-ban/quyet-dinh-so-149-2001-qd-btc.aspx), đoạn 05 tới 12 và 24.
- Thông tư 99/2025/TT-BTC: mới đọc bài chép lại về [621](https://amis.misa.vn/257663/tai-khoan-621-theo-thong-tu-99/), [627](https://ketoanleanh.edu.vn/kinh-nghiem-ke-toan/tai-khoan-627-chi-phi-san-xuat-chung-theo-thong-tu-99-2025-tt-btc.html), [632](https://ketoanleanh.edu.vn/kinh-nghiem-ke-toan/tai-khoan-632-gia-von-hang-ban-theo-thong-tu-99-2025-tt-btc.html), [641](https://esaudit.com.vn/tai-khoan-641.html); chưa đọc phụ lục gốc.
- [1] Nghị định 320/2025/NĐ-CP, Điều 9 khoản 1 điểm c (trả không dùng tiền mặt) và điểm i (huỷ hàng, phế phẩm): đọc qua [bản hợp nhất 74/2026](https://echat.vn/vi/van-ban/law/74-2026-vbhn-nd-btc) do trang ngoài nhận dạng chữ, số điểm có thể lệch; chưa đối chiếu bản gốc.
- [2] [Thông tư 20/2026/TT-BTC](https://luatvietnam.vn/thue/thong-tu-20-2026-tt-btc-quy-dinh-chi-tiet-luat-thue-thu-nhap-doanh-nghiep-428454-d1.html), Điều 3 khoản 7 và khoản 9 điểm g, i; áp dụng từ kỳ tính thuế 2025.
- [3] [Nghị định 181/2025/NĐ-CP](https://thuvienphapluat.vn/van-ban/Thue-Phi-Le-Phi/Nghi-dinh-181-2025-ND-CP-huong-dan-Luat-Thue-gia-tri-gia-tang-646124.aspx), Điều 6, Điều 23 khoản 1, khoản 7 và Điều 26 khoản 3. Nghị định 144/2026/NĐ-CP sửa từ 20/06/2026; các bản tóm tắt đã đọc không thấy sửa những điểm này.
- [4] Nghị định 254/2026/NĐ-CP (Công báo số 402 ngày 16/07/2026), Điều 4 khoản 1 và Điều 7 khoản 8; hiệu lực 01/07/2026, thay Nghị định 123/2020 và 70/2025.
- Trước khi dùng cho tờ khai hay báo cáo tài chính: mở văn bản gốc, kiểm còn hiệu lực và có văn bản sửa đổi không.

### Chốt tháng, theo thứ tự
1. Món có bán mà chưa có công thức: về 0 hoặc có danh sách.
2. Lệnh treo, mẻ chưa ghi, hoá đơn chưa trừ kho: xử hết hoặc có lý do từng dòng.
3. Phiếu chuyển, xuất huỷ, xuất dùng, phiếu nhập còn nháp.
4. Kiểm kê cuối kỳ. Sửa đơn vị, quy đổi trước khi ghi.
5. Giá: phiếu nhập giá 0, hoá đơn chưa về, giá lệch lớn, việc tính lại giá còn chờ hoặc lỗi.
6. Tồn âm; tồn có lượng không có tiền; tồn có tiền không có lượng.
7. So thực dùng với định mức, giải thích các dòng lớn nhất.
8. Tập hợp 621, 622, 627 theo bếp; xác định dở dang và phần vượt mức. Soát đủ hồ sơ huỷ, biên bản kiểm kê theo phần Thuế và hồ sơ; khoản thiếu giấy thì gắn cờ.
9. Lập đề nghị kết chuyển, kèm bảng tính. Kế toán trưởng duyệt và ghi.
10. Đối chiếu bốn cặp: sổ kho với sổ cái 152, 1551; 621 với phiếu sản xuất; dư 154 với dở dang cuối kỳ; 632 với hoá đơn đã trừ kho.
11. So giá thành từng mã với tháng trước và giá công thức; giải thích chênh lớn. Khoá kỳ ngày 10 tới 15 tháng sau.

Cặp nào không khớp thì ghi số chênh và danh sách chứng từ, không tạo bút toán cho vừa số.

Khi còn nhiều hoá đơn chưa trừ kho, lãi gộp tính từ giá vốn trên sổ bị cao ảo. Báo cáo quản trị dùng doanh thu thuần trước thuế trừ số lượng × giá công thức, và ghi rõ là ước tính.

## 12. Giá bán và giá sỉ

- Đưa giá vốn và giá bán về cùng nền trước thuế GTGT, cùng đơn vị, cùng size.
- Tỷ lệ vốn nguyên liệu = giá vốn / giá bán trước thuế. Lãi gộp nguyên liệu = giá bán trước thuế - giá vốn. Đây chưa phải lãi của bánh vì chưa trừ công, mặt bằng, phí sàn, giao hàng, khuyến mại.
- Giá đề xuất trên app = giá vốn × hệ số nhóm, làm tròn lên nghìn. Đây là gợi ý; giám đốc chốt.
- Giá vốn còn tạm tính thì không đề nghị tăng giảm giá bán.
- Thuế từ 01/01/2027 đổi 8 lên 10 phần trăm cho hàng đang 8, giữ nguyên giá bán. Doanh thu thuần vì vậy giảm: tính lại tỷ lệ vốn.
- Giá sỉ: so vốn nguyên liệu với giá sỉ trước thuế, tối đa theo Cài đặt (đang là 40 phần trăm). Giá hợp đồng thấp hơn mức sàn (bảng Sỉ lớn), hoặc món chưa có giá ở bảng đó, thì Kế toán duyệt trước. Tính thêm bao bì, giao hàng, công nợ, đổi trả khi khách lấy ít.
- Bánh sỉ dùng chung mã và công thức với bánh lẻ, chỉ khác giá. Bánh sỉ khác khối lượng thật thì mới là mã riêng.
- Đề xuất nào tốn tiền phải kèm tổng chi phí ước tính.

## 13. Hàng theo mùa, sỉ số lượng lớn

1. Cần mua = số bánh × định mức - tồn dùng được - hàng đang về. Tách phần đã giữ cho đơn khác.
2. Hao và dự phòng ghi thành dòng riêng, không cộng ngầm vào định mức.
3. Quy về số thùng, kg phải mua; kiểm hạn dùng, hàng dư sau mùa, bao bì in riêng.
4. Tính vốn cả lô: nguyên liệu, bao bì, công thêm giờ, hàng dư không bán được.
5. Hết mùa: đối chiếu làm, bán, huỷ, còn; ghi bài học cho năm sau.

## 14. Lịch làm việc

**Hằng ngày**
- Bảng máy tự ghi sản xuất đêm qua và lý do chưa ghi.
- Phiếu nhập giá 0 hoặc giá lệch, phiếu đề xuất công thức và món mới, mẻ còn mở.
- Phiếu đếm có chênh lớn, tồn âm, hoá đơn chưa trừ kho quá một ngày.

**Hằng tuần**
- Báo cáo hao hụt sáng thứ Hai.
- Món có bán chưa có công thức; công thức có dòng thiếu giá; công thức cha trỏ bản cũ.
- Món vượt mục tiêu vốn; năm nguyên liệu đổi giá làm vốn tăng nhiều nhất.

**Hằng tháng**: mục 11. Rà hệ số, mã thay thế, mã không dùng, giá sỉ.

Báo giám đốc gọn: việc đã xử, số tiền ảnh hưởng, việc cần quyết kèm khuyên chọn. Mỗi con số có loại giá và mức chắc chắn.

## 15. Ca mẫu để tự thử

| Tình huống | Làm đúng |
|---|---|
| Vừa sửa công thức thân bánh, tổng chi phí trên BOM bánh không đổi | Đọc màn Giá vốn tạm tính; giải thích tổng kia lấy giá kho mẻ cũ |
| Giá công thức gấp rưỡi giá mẻ gần nhất | So từng dòng với phiếu; tìm dòng mẻ không trừ và dòng định lượng nghi dư; báo tạm tính kèm khoảng giá, hỏi bếp |
| Bếp cân mẻ ra ít hơn sản lượng trên công thức | Hỏi định lượng ở bánh cha đã cộng hao chưa. Có rồi thì giữ nguyên, hạ sản lượng là tính hao hai lần |
| Trái cây giá một gram gấp nghìn lần bình thường | Kiểm quy đổi kg và gram trước, chưa kết luận tăng giá |
| Phiếu bếp ghi mẻ ra chưa bằng nửa lượng cho vào | Hỏi lại cân; có thể ghi nhầm số của một phần. Chưa ghi công thức |
| Giá nguyên liệu bằng 0 | Báo thiếu giá, tìm hoá đơn; không tính món đó rẻ |
| Kiểm kê thừa số tiền rất lớn | Kiểm quy đổi và đơn vị gõ; chưa ghi sổ |
| Bánh ổ bán mang đi, công thức không có dòng hộp | Báo "ruột bánh", nói rõ chưa gồm hộp, đế; đề nghị thêm dòng. Chưa gọi là giá vốn bánh |
| Vừa thêm hộp vào công thức, cửa hàng vẫn khai hộp đó ở Xuất kho phục vụ bán hàng | Soát mẻ đã ghi trước lúc đếm chưa; phần của bánh không khai lại, chỉ khai phần đưa thêm |
| Mua một nhà cung cấp hai lần trong ngày, mỗi lần 3 triệu, trả tiền mặt | Cộng lại là 6 triệu: gắn cờ cả chi phí lẫn thuế đầu vào, báo kế toán trưởng |
| Cuối tháng có nhiều phiếu huỷ bánh, chỉ có ảnh | Bút toán vẫn 6328; liệt kê giấy còn thiếu, gắn cờ thuế, đưa kế toán trưởng. Không nói "đã được trừ thuế" |

## 16. Chưa chốt, không tự áp

1. Cách đưa nhân công trực tiếp và chi phí sản xuất chung vào giá thành: tiêu thức phân bổ, công suất bình thường. Từng có đề nghị chỉ tính nguyên liệu và bao bì, còn công và chi phí chung tính vào kỳ; đề nghị này khác chuẩn mực số 02 nên phải hỏi kế toán trưởng.
2. Cách tính dở dang cuối kỳ và mức hao bình thường theo từng nhóm bánh.
3. Bút toán 622, 627 theo Thông tư 99 và hồ sơ đi kèm.
4. Chặn bán món mới chưa có công thức: mới thống nhất hướng, chưa làm.
5. Hộp trong công thức nhưng mới đóng lúc giao: giữ 621 hay ghi 6412; cách xử số hộp thu lại khi huỷ bánh.
6. Huỷ bánh hằng ngày: gom một bộ hồ sơ theo tháng hay mỗi lần một bộ; phiếu của app cần thêm giấy nào.
7. Thuế GTGT đầu vào của hàng hết hạn phải huỷ, hao vượt định mức nội bộ, kiểm kê thiếu không rõ nguyên nhân: Nghị định 181 không gọi tên từng trường hợp. Hỏi kế toán trưởng, cần thì hỏi cơ quan thuế bằng văn bản.
8. Chụp ảnh, mời đối tác nếm, ăn ca: xếp vào phục vụ sản xuất, kinh doanh (không lập hoá đơn), hàng mẫu, hay tiêu dùng nội bộ (lập hoá đơn). Quy định chia theo mục đích nhưng không gọi tên ba việc này.
9. Mức hao được trừ khi tính thuế thu nhập: chưa tìm thấy mức do nhà nước ấn định cho bánh. Các bài viết nói khác nhau về định mức doanh nghiệp tự ban hành, nên chưa áp.

Chỗ tài liệu đang lệch: sổ tay kho còn ghi hao hụt ngoài định mức chuyển sang 811, trong khi luật mới là giữ 6328; sổ tay Giá vốn tạm tính ghi "chưa gồm bao bì" trong khi máy cộng cả dòng bao bì có trong công thức.
