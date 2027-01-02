# Nghiệm thu (2c) và trách nhiệm người rà (H10)

Giữ số mục cũ (2c, H10, H10.5) để các tài liệu và skill dẫn tới vẫn tìm được.

<!-- Chuyển nguyên văn ngày 22/11/2026 (PR luật gọn), từ AGENTS.md dòng 296 tới 359. Luật gốc: [AGENTS.md](/AGENTS.md). -->

## 2c. Nghiệm thu nghiệp vụ, giao diện và bàn giao (17/11/2026)

1. **Chốt việc người dùng cần hoàn thành.** Trước khi code, ghi ngắn vai
   thao tác, kết quả cần đạt, trạng thái đổi và việc có ghi sổ/trừ kho hay
   không. Chỉ rõ người duyệt hoặc chính sách tự động đã được anh Việt duyệt
   cho nghiệp vụ đó. Áp H10.5 cho kế toán; kiểm từ chứng từ nguồn tới số tiền,
   tài khoản và bước quyết định. Thay đổi luồng ghi nhận cần nêu rõ trong PR.
2. **Bố cục giúp thao tác.** Dùng màn mẫu đã duyệt và thành phần chung ở 2b:
   ưu tiên thông tin để quyết định, một hành động chính, cùng thứ tự khối,
   khoảng cách, màu trạng thái, vị trí nút và cách căn số. Khi sửa thành phần
   dùng chung, rà các màn chịu ảnh hưởng. Ghi số bước hoặc phần nhập lại đã
   giảm nếu PR thay luồng. Mục 2b vẫn giữ chuẩn 44 điểm và chữ từ 13 điểm.
3. **Mọi ngoại lệ có đường giải quyết.** Với đồng bộ, thiếu quy đổi, tài
   khoản hay đối soát, hiển thị bản ghi đã nhận, lý do chờ, bộ phận xử lý và
   đường sửa/chạy lại phù hợp quyền. Xử lý xong phải cập nhật trạng thái.
   Bộ lọc có cách mở rộng phạm vi. Giữ bộ lọc và vị trí cuộn khi quay lại,
   trong phạm vi quyền hiện hành. Máy chủ kiểm mã danh mục tại mọi đường ghi,
   gồm app, Desk, import và tác vụ nền. Giữ 0/False/rỗng nếu hợp lệ theo từng
   trường; phân biệt thiếu khóa với giá trị đã chọn, kiểm lưu rồi đọc lại.
4. **Dữ liệu cũ và thao tác đang dở.** Khi đổi lưu dữ liệu, kho, thanh toán
   hoặc giao thức, kiểm phiếu cũ, tab mở từ phiên bản trước, gửi lại do mất
   phản hồi và phản hồi đến muộn. Giữ dữ liệu đã nhập, khóa chống trùng và
   đọc lại kết quả lần trước. Quyền và phạm vi phải được kiểm tại máy chủ.
5. **Cổng giao diện trước bàn giao.** Liệt kê các màn/sheet mới hoặc sửa và
   kết quả theo 2b; ghi mục không áp dụng cùng lý do. Chạy chuỗi từ nút vào
   đến lưu và mở lại bằng vai nhân viên tương ứng trong môi trường kiểm,
   trên điện thoại 390x844 và desktop. Kiểm 0/1/nhiều dòng, tên dài, thiếu ảnh,
   bàn phím mở, mạng chậm/lỗi khi liên quan; nút không che nội dung hay bị
   lớp khác chặn. Chụp và tự mở ảnh có CSS thật, ghi SHA, vai, viewport và
   nguồn dữ liệu. DOM giả không có CSS chỉ kiểm hành vi. Dùng fixture giả
   để đưa ảnh lên PR công khai; thiếu bằng chứng thì ghi rõ phần chưa đạt.
   Dùng lại bộ kiểm và dữ liệu mẫu; tự động đo các lỗi lặp như tràn, che nút,
   cỡ chạm, còn người rà xem bố cục và luồng. Codex rà gộp ngay vòng đầu.
6. **Sau triển khai.** Kiểm SHA live, migrate và luồng bị đổi theo vai và
   thiết bị phù hợp trong quyền đã cấp; tài khoản admin không đại diện mọi
   vai. Đối chiếu lỗi với baseline, cùng thao tác và bằng chứng nguyên nhân;
   thời điểm xuất hiện chỉ giúp khoanh vùng. Lỗi cũ tái xuất hiện nhiều hơn
   cũng cần điều tra. Ghi rõ lỗi còn tồn, người xử lý và hạn chế nghiệm thu.
   Gửi anh Việt bản tin sẵn để dán Zalo, chỉ gồm bộ phận có việc: màn nào,
   nút nào, kết quả mong đợi và dữ liệu cần tạo để tính năng hiện. Bàn giao
   phải mở được trên điện thoại trong phạm vi chia sẻ đã duyệt; tránh chỉ
   dẫn đường dẫn local khi anh đang dùng mobile. Gửi tới bộ phận theo quyền.
7. **Một đầu mối và một bản bàn giao hiện hành.** Mỗi việc có owner, PR,
   base/head SHA, phần đã đạt, phần còn thiếu và bước tiếp. Trước nhận việc,
   kiểm phiên khác đang sửa; nhận nguyên diff/patch trên đúng nền, áp một lần.
   PR giữ trạng thái code/review; instruction project giữ công cụ theo môi
   trường và dẫn về luật chung này. Ghi trở ngại kèm môi trường/thời điểm,
   kiểm lại khả năng công cụ hiện tại, ưu tiên CLI/API được phép khi có.
   Không suy lỗi một phiên thành lỗi mọi phiên hay vượt hạn chế truy cập.
8. **Ghi chép gọn và đo hiệu quả.** Đầu phiên tìm theo việc/PR rồi đọc bản
   bàn giao mới nhất; không nạp toàn bộ lịch sử. Ghi chép Claude theo
   instruction project vào Drive, có mục lục theo việc, PR, SHA và bước tiếp;
   Codex giữ nhật ký workspace theo instruction được giao. Chỉ dẫn nội bộ và
   dữ liệu kế toán/khách lưu ở nơi có quyền phù hợp, không đưa lên repo công
   khai. Dọn tài liệu cũ theo luật lưu trữ trong instruction project: chép
   phần còn việc mở sang Drive trước khi xoá. Ghi mốc bàn giao khi đổi phần
   việc, gom bài học tái sử dụng khi chốt PR. Áp H10 để rà delta và báo gộp.
   Đo hiệu quả qua mười PR tiếp theo: số vòng bàn giao và review, số SHA bàn
   giao đã được rà, lỗi có sẵn phát hiện muộn, lỗi mới sau lần sửa, thời gian
   chờ bench. Người bàn giao ghi số của PR mình trong comment bàn giao cuối;
   Codex gom sau PR thứ mười và gửi anh Việt một bản tổng để chỉnh quy tắc.

### 2c.9. Thiết kế để khó nhầm, không chỉ cảnh báo sau khi nhầm (02/01/2027)

Áp cho app, Desk, web khách, nội dung in và thông báo dẫn người dùng làm việc.
Bổ sung cho 2b và 2c, không thay mẫu giao diện, nhận diện, thuật ngữ, luồng đã
duyệt. Tiếp thu phần còn giá trị của [PR #753 đã đóng chưa merge](https://github.com/thevagabondpatisserie/vagabond/pull/753);
không chép nhánh cũ, không tạo skill thứ hai.

Trước code, dùng [skill giao việc UX/UI](/.agents/skills/vagabond-uxui-giao-viec/SKILL.md):
chốt vai nào cần làm gì, dữ kiện phân biệt lựa chọn đúng, hậu quả bấm nhầm
và ai xử lý. Thứ tự ưu tiên phòng lỗi (poka-yoke):

1. **Bỏ cơ hội nhầm.** Một việc một nơi chính, một hành động chính theo trạng
   thái. Mở từ đơn/phiếu/việc cần làm thì đi đúng đối tượng, không bắt nhớ mã,
   chọn lại ở màn khác hoặc tìm nút tương tự. Chỉ đưa lựa chọn đủ điều kiện.
   Nếu nguồn xác định duy nhất theo nghiệp vụ đã duyệt, tự điền và cho biết
   căn cứ. Nhiều ứng viên thì không đoán từ tên, số tiền hoặc lấy dòng đầu;
   cho chọn hoặc chuyển đúng vai xử lý. Tự động hóa không tự mở quyền hay
   suy chính sách.
2. **Phân biệt ngay trước khi bấm.** Thẻ hiện đủ dữ kiện quyết định, tùy việc:
   mã, kho/điểm bán, giờ/ca, cỡ/đơn vị, bên nhận, số còn thu/chi. Không mất
   phần phân biệt khi rút gọn tên; không đổ toàn bộ dữ liệu lên thẻ. Màu đi
   kèm chữ, một trạng thái một nghĩa theo [quy tắc chữ ERP](/docs/quy-tac-chu-erp.md).
   Số đếm, danh sách, bộ lọc và chi tiết cùng nguồn, phạm vi, mốc thời gian;
   nói rõ số dự kiến và số đã ghi sổ nếu khác nhau.
3. **Tự điền an toàn, giữ lựa chọn đã chốt.** Phân biệt mặc định máy, đã chọn
   rõ, chưa nhập và số 0 hợp lệ. Đổi khách/kho/ngày/điểm thì tính lại trường
   phụ thuộc, chỉ giữ lựa chọn còn hợp lệ; nếu dữ kiện ảnh hưởng quyết định
   thay đổi, báo phần thay đổi và xác nhận lại, không tự ghi. Máy chủ kiểm
   lại quyền, định danh, trạng thái và căn cứ ngay trước khi ghi; tab cũ
   không vượt được điều kiện máy chủ.
4. **Nút nói đúng hậu quả.** Trước khi thu/chi, ghi sổ, duyệt, hủy, gửi ra
   ngoài, hiện đối tượng, số lượng/tiền, nơi đi/nơi đến và hậu quả liên quan;
   dùng thành phần xác nhận sẵn có theo 2b. Không hỏi thêm mọi nút vô hại;
   cho hoàn tác nếu nghiệp vụ cho phép, không xóa chứng từ đã ghi sổ. Không
   gọi mới xếp hàng là Đã xong: phân biệt đang làm, chờ xác minh, thất bại
   và đã hoàn tất khi có căn cứ. Không tự gửi lại khi chưa rõ lần trước.
5. **Không có ngõ cụt.** Tại lỗi hoặc việc chờ: đã làm được gì, vướng gì, ai
   xử lý, việc tiếp theo. Nút sửa/thử lại dẫn đúng đối tượng và quyền;
   không chỉ sang màn/nút không tồn tại. Giữ dữ liệu đã nhập. Lỗi nhiều
   dòng chỉ rõ phần cần sửa, không che câu chặn. Việc chưa xong còn tìm được;
   phân biệt rỗng do lọc, không có dữ liệu, đang tải, thiếu quyền và tải lỗi.
6. **Giữ UX/UI nhất quán và nhẹ.** Dùng thành phần hiện có theo [2b](/vagabond/public/js/bep/AGENTS.md),
   không tự vẽ CSS hoặc thêm chip cho đủ. Tránh chữ lặp và khối chỉ đọc lấn
   việc cần bấm. Giữ bộ lọc, vị trí cuộn, lựa chọn, tiêu điểm và nháp khi
   quay lại hay mạng chậm; không vẽ đè ô đang gõ tiếng Việt. Kiểm điểm chạm,
   tương phản, tên dài, bàn phím mở, phóng chữ và điều hướng bàn phím khi
   liên quan. Không đổi chuẩn thiết kế đã duyệt. Bản in phải đọc được trên
   PDF thực tế, giữ đủ ký tự dùng để nhận diện, không chỉ xem HTML.
7. **Hiệu năng là UX.** So thời gian từ bấm tới lúc có thông tin dùng được
   trên cùng dữ liệu, thiết bị và mạng, tách máy chủ/mạng/render. Với màn bị
   đổi hiệu năng hoặc thành phần dùng chung, thử 1/nhiều dòng, tránh truy vấn
   từng dòng, gọi tuần tự thừa, vẽ lại toàn màn. Tác vụ lâu có phản hồi rõ,
   không khóa giao diện vô cớ. Không đánh đổi tính đúng lấy tốc độ.

**Hai lượt kiểm theo vai cho mọi PR đổi giao diện**, kể cả nhãn, trạng thái,
thành phần chung. Tác giả tự thử, reviewer độc lập làm việc dễ nhầm nhất trước
khi đọc hướng dẫn bấm của tác giả. Viết đề bài bằng việc cần làm, không chỉ
tên nút; chốt đáp án từ dữ liệu giả/quy tắc độc lập.

- Lượt một: bắt đầu từ nơi người dùng thường vào (kể cả mở link thẳng), nhìn
  màn và tìm cách hoàn thành. Ghi chỗ phải đoán, bấm thừa, tra màn khác, hỏi
  người khác; trước hành động có hậu quả phải biết mình đang xử lý cái gì.
- Lượt hai: dùng cặp dữ liệu giả gần giống nhau, chỉ khác một chi tiết quyết
  định, và một trường hợp thực sự trùng. Thử ghi/lưu trên môi trường thử,
  đọc lại kết quả, không chỉ tin lời báo thành công.

| Vai | Cặp dễ nhầm | Điều phải chứng minh |
|---|---|---|
| Quản lý duyệt công | Cùng người, cùng ngày nhưng khác giờ/ca; ca chồng giờ | Thấy giờ, điểm, công và căn cứ, duyệt đúng ca |
| Thu ngân | Hai đơn cùng tiền, khác số còn nợ; giao dịch có hai mã | Đúng đơn, không tự chốt mơ hồ, số còn thu và sổ khớp |
| Kho | Cùng món khác lô/kho/đơn vị, nhận nhiều đợt | Đúng kho, lô, số lượng và đơn vị, không ghi nhầm |
| Kế toán | Cùng tổng tiền, khác người nhận hoặc phân bổ | Đúng bên nhận, tài khoản, từng dòng và không chi hai lần |
| Sales/khách | Cùng tên khác cỡ/điểm nhận; đổi ngày, tab cũ | Màn, phí, tồn, giỏ và yêu cầu gửi cùng lựa chọn |

Bằng chứng theo 2c.5: CSS thật, 390x844 và desktop, thêm khổ hẹp/WebKit
hoặc máy quầy khi liên quan; ảnh trước/sau nếu đổi bố cục. Kiểm cả lúc đã
chọn, mở bàn phím, quay lại và lỗi mạng. Đừng suy kết quả iPhone thật từ
giả lập. Site thật chỉ thao tác đọc an toàn trong quyền đã cấp, không ghi.

Ghi gọn trên PR: **vai + việc / bẫy / mong đợi và thực tế / môi trường,
SHA, ảnh hoặc ca / Đạt, Trượt, Chưa kiểm hoặc Không áp dụng có lý do**.
Thiếu dữ kiện khiến người dùng quyết định sai, mất chức năng, không có
đường giải quyết hoặc sai tiền/kho/quyền là lỗi chặn. Tách thẩm mỹ và cải
tiến độc lập. Cần quyết định nghiệp vụ/nhận diện mới thì hỏi anh Việt kèm
phương án, đánh đổi. Thiếu bằng chứng bắt buộc thì chưa nghiệm thu.


---

<!-- Chuyển nguyên văn ngày 22/11/2026 (PR luật gọn), từ AGENTS.md dòng 34 tới 48. Luật gốc: [AGENTS.md](/AGENTS.md). -->

## H10. Trách nhiệm của người rà

1. **Vòng đầu rà theo nghiệp vụ từ đầu đến cuối.** Đọc yêu cầu và toàn bộ thay đổi so với nền. Với mỗi nghiệp vụ bị đổi, lần từ nút/API tới nơi quyết định và nơi ghi kết quả. Kiểm các lối vào dùng chung như Desktop, app, nhập tệp hoặc tác vụ nền nếu có. Khi thấy lỗi, chính Codex phải tìm các chỗ cùng nguyên nhân trong phạm vi thay đổi và các hàm gọi liên quan. Gộp các vị trí vào một nhận xét. Chỗ chưa chứng minh được ghi rõ là câu hỏi.
2. **Nêu điều kiện để khép từng lỗi.** Ghi ai thao tác, trong tình huống nào, kết quả nào sai, bằng chứng ở đâu, và sau khi sửa cần quan sát điều gì. Một lỗi chặn cần dẫn tới sai nghiệp vụ hoặc vi phạm yêu cầu cụ thể. Góp ý dễ đọc và cải tiến ngoài phạm vi để riêng. Gom tóm tắt một lần ở cuối vòng, dẫn tới nhận xét theo dòng nếu có.
3. **Vòng sau chỉ rà phần đã đổi và phần có thể bị ảnh hưởng.** Ghi SHA nền, SHA đã rà và SHA mới. Đọc các lỗi còn mở, thay đổi từ lần trước và các luồng dùng lại đoạn vừa sửa. Khi có rebase hoặc ghép nhánh, so cả nền mới. Mở rộng rà nếu quy tắc chung, quyền, thuế, ghi kho hoặc ranh giới giao dịch thay đổi. Có thể chốt một lỗi khi ca kiểm phân biệt được hành vi cũ với mới. Nếu cách sửa khác dự kiến nhưng đạt yêu cầu, chấp nhận kết quả.
4. **Mốc hai vòng dùng để tìm nguyên nhân chậm.** Nếu vòng sau mới phát hiện lỗi cùng nguyên nhân ở đoạn đã có từ vòng đầu, ghi cả phần Codex đã rà sót. Nếu lỗi do thay đổi mới, ghi commit đưa lỗi vào. Phần còn tranh luận cần một ca phân xử hoặc một quyết định nghiệp vụ. Lỗi tác động tiền, kho, quyền hoặc số liệu tiếp tục chặn cho tới khi có bằng chứng. Quyền merge/deploy theo chỉ định riêng.
5. **Cổng kế toán kiểm ý nghĩa bút toán.** Với thay đổi thuế, giá vốn hoặc thanh toán, ca bench đối chiếu từ chứng từ nguồn đến số tiền, chiều Nợ/Có và đúng TK theo nghiệp vụ. Kiểm hoàn nguyên hoặc gửi lại khi luồng cho phép. Bất kỳ đường mới nào có thể ghi sổ đều phải chỉ ra thao tác duyệt của kế toán hoặc chính sách tự động đã được anh Việt duyệt cho đúng nghiệp vụ. Dùng dữ liệu giả trong PR công khai.
6. **Mỗi lần bàn giao gọi review một lần trên SHA cuối.** Các lô tải lên có thể tạo nhiều commit. CI vẫn chạy theo cổng hiện có. Khi SHA và nền đã rà không đổi, chỉ mở lại nếu có bằng chứng mới hoặc cổng kiểm đổi kết quả. Số liệu đo hiệu quả ghi ở mục 2c.8.

### Hướng dẫn áp dụng H3, H5 và H8.1

- H3: Sau khoảng 15 phút, nếu chưa chứng minh được, ghi điều kiện còn thiếu và chọn phép kiểm quyết định. Với lỗi đồng thời hoặc giao dịch cần cho hai phiên bench chạy đan xen thực sự khi hành vi phụ thuộc cơ sở dữ liệu.
- H5: Chạy từng thay đổi cố tình phá hành vi trong bản thử cô lập. Nếu một lớp khác vẫn bảo vệ đúng kết quả, ghi lớp đó. Khi cần kiểm hợp đồng của từng lớp, viết ca riêng. Chỉ kết luận một lỗi có thể đến tay người dùng khi có bằng chứng trên đường thao tác tương ứng.
- H8.1: Khóa phần đọc quyết định lần ghi trên tài nguyên dùng chung. Đọc lại trạng thái quyết định trong cùng giao dịch sau khi lấy khóa. Báo cáo chỉ đọc có thể dùng ảnh chụp nhất quán. Thêm khóa dàn trải gây chờ mà chưa chắc ngăn được sai tiền.

### H10.7. Kiểm phản chứng theo rủi ro, từ thiết kế đến phát hành (02/01/2027)

Trước code, nêu vài cách tính năng có thể sai nghiêm trọng nhất (pre-mortem)
và kết quả **không được xảy ra**. Với hợp đồng dữ liệu, trạng thái, quyền,
tiền/kho hay tích hợp, chốt nguồn sự thật, cửa ghi, bất biến, ranh giới giao
dịch, đường lỗi/phục hồi và phần không được chạm. Ghi phương án và đánh đổi
trong hồ sơ issue/PR hiện có khi thay kiến trúc. Mục nào chưa có nghiệp vụ
đã duyệt thì hỏi trước, không đoán.

Reviewer tự lập phản ví dụ từ yêu cầu và đường chạy, không chỉ kiểm ca tác
giả đã viết. Ưu tiên negative/adversarial test, giữ đối chứng đúng tối thiểu
để tránh chặn nhầm và không bỏ ca hồi quy/cổng bắt buộc. Chọn kỹ thuật phù
hợp theo danh sách rủi ro của [luật gốc](/AGENTS.md), H5, H8,
[sổ mẫu lỗi](so-mau-loi.md); không biến tất cả thành cổng mới.

| Câu hỏi phản chứng | Kỹ thuật và bằng chứng | Bài học |
|---|---|---|
| Màn có đúng số thật không? | Invariant/independent oracle: chốt từng dòng, đơn vị, quyền, trạng thái và số đếm; không dùng hàm đang thử để tự tính kỳ vọng. So UI, payload, DB, GL/SLE khi liên quan. | [#1343](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8249332708) tổng đúng nhưng phân bổ sai; [#1450](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8280742967) giá và nhãn khác tập cỡ |
| Dữ liệu đẹp đã đủ chưa? | Boundary/equivalence/property-based: 0/1/nhiều, rỗng, thiếu khóa, âm, trùng, số sát ngưỡng, đơn vị, làm tròn, các tổ hợp rủi ro. Dữ liệu giả, seed tái hiện và thu nhỏ phản ví dụ, có giới hạn. | [#1466](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8285958775) lấy nhóm số đầu thay số đầy đủ |
| Chia lô hoặc đảo thứ tự có làm đổi kết quả? | Metamorphic/differential: cùng dữ liệu chạy một lượt/nhiều lượt, khác thứ tự khi nghiệp vụ cho phép; đối chiếu lõi hoặc đáp án độc lập, không lấy bản cũ sai làm chuẩn. | [#1467](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8286875882) chia sao kê làm mất việc cần soát |
| Có chuyển trạng thái cấm nào lọt qua? | State-machine: thử bỏ bước, hủy, duyệt lặp, đổi kỳ, nháp cũ; đọc lại DB và UI trên các cửa ghi áp dụng. | [#1456](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8284756663) nháp cũ và nháp đã khóa cùng docstatus |
| Hai người, worker chết, timeout sau tác động? | Hai phiên DB thật đan xen đúng điểm tranh chấp; fault injection tại biên trước/sau tác động, sự kiện trùng/trễ, retry/idempotency. Kiểm số chứng từ, trạng thái chờ, phục hồi và không tác động ngoài ý muốn. | [Bài học #246, #210, #476](/docs/bai-hoc-su-co.md) về khóa, retry HTTP, đọc sau khóa |
| Chỉ ẩn nút đã đủ an toàn? | Threat modeling/abuse case: vai sai, đổi ID, pháp nhân, điểm bán, từ client, quyền bị thu hồi, gọi thẳng API. Từ chối không ghi và không rò dữ liệu. | [#1125](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8140222675) thu lại quyền khi sửa lời mời |
| Ca kiểm có tự che lỗi? | Đỏ trên lỗi cũ, xanh sau sửa, đột biến theo H5; đúng entrypoint, đúng phiên mã, không gọi thêm bước chữa lỗi hoặc skip assertion bằng cùng điều kiện sai. Ghi mutant sống và lý do, không chỉ báo phần trăm. | [#1334](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8244637309) fixture từ chính danh sách cần kiểm; [#1456](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8284756663) skip cùng điều kiện sai |
| Lần nâng cấp đầu chạy đúng? | Dựng schema/dữ liệu cũ giả, chạy đúng thứ tự migrate; kiểm trạng thái sau lần một, lần hai chỉ kiểm lặp an toàn. Thử lỗi giữa chừng; không gọi patch thêm để ca tự xanh. | [#1456](https://github.com/thevagabondpatisserie/vagabond/issues/1120#issuecomment-8284981474) bản vá trước cột cần dùng |

Mọi phá lỗi, fuzz, race, diễn tập hồi phục chỉ thực hiện trên bản cô lập, dữ
liệu giả. Giữ nguyên [luật Bench](/vagabond/khung/kiem_that/AGENTS.md), không
gỡ hàng rào giao dịch/HTTP/job/thư để thử. Nếu cần thử giao tranh hoặc rollback
thật ngoài khung hiện có, phải có môi trường riêng cách ly và được phép.
Không thử ghi, tạo đơn, gửi thông báo/hóa đơn thật, sửa dữ liệu lịch sử.

### H10.8. Tăng tốc bằng phòng lỗi và dùng lại bằng chứng

- Trước code: lấy đúng issue/claim, main, diff, tra bài học theo loại việc;
  chọn mẫu bằng `cong_cu/mau_loi.py`. Tìm các đường dùng chung, một lõi quyết
  định và một nguồn số. Thấy một lỗi thì quét cùng nguyên nhân theo H2, không
  vá từng biểu hiện. Thay hợp đồng phải kiểm các điểm gọi cũ/mới.
- Trong lúc làm: chạy ca hẹp + phản chứng trước, ghi ca đỏ đầu tiên, dùng lại
  lượt CI đúng bản, không bấm chạy tay trùng. Bộ đầy đủ và hai lượt migrate,
  Bench thật, trình duyệt, cổng kế toán vẫn theo luật gốc. Chỉ song song khi
  chứng minh cách ly và không mất kiểm rò trạng thái; không đổi kỳ vọng cho
  xanh. Tách lỗi runner, fixture, nghiệp vụ, đặc tả chưa chốt.
- Bàn giao: ghi đúng head/base, phạm vi, bằng chứng, phần chưa kiểm và finding
  mở. Vòng đầu quét toàn diff theo loại nguyên nhân; vòng sau rà delta, phần
  ảnh hưởng và finding mở. Không chạy lại ca đã đạt nếu mã/nền/môi trường vẫn
  hợp lệ; đổi nguồn, dependency hay hợp đồng thì đánh giá lại. Giữ cổng cuối
  đúng head và main, luật dừng, không gọi model lặp khi đang chờ CI.
- Học từ PR cũ: xác minh đã merge, đóng hay gộp; đối chiếu nội dung trên main,
  ghi đã hấp thụ, lỗi thời hay còn thiếu, kèm liên kết. Không cherry-pick
  nguyên một PR tài liệu cũ. [#753](https://github.com/thevagabondpatisserie/vagabond/pull/753)
  là ví dụ đóng chưa merge; [#1120](https://github.com/thevagabondpatisserie/vagabond/issues/1120)
  đã có sổ lỗi và đo tốc độ, không tạo workflow bot trùng. Cùng lỗi lặp thì
  đề xuất test hành vi và đột biến qua sổ hiện có, chưa chứng minh thì chưa
  làm điều kiện chặn. Không biến log/comment hay dữ liệu thật thành luật máy.

### H10.9. Lớp chuyên nghiệp ngoài kiểm thử và review

Với thay đổi rủi ro theo luật gốc, ngoài phản chứng còn xem: hợp đồng API
và dữ liệu tương thích bản cũ; quyền tối thiểu, bất biến và giao dịch; quan
sát khi lỗi lọt; triển khai và phục hồi. Ghi dấu vết trạng thái/tác vụ/chứng
từ có căn cứ, phân loại lỗi, cảnh báo đúng vai, không spam, không nhầm chờ
xử lý với thành công. Không ghi PII/secret vào log công khai. Thiết kế
đường thử lại/đối soát và rollback phù hợp, kể cả schema, dữ liệu và tác
động ngoài. Với màn quan trọng đề xuất ngưỡng độ trễ/tỷ lệ thành công
(SLO), kiểm tải và diễn tập phục hồi trên bản sao thử. Triển khai theo
nhóm nhỏ/feature flag chỉ khi cơ chế đã có và được phép. Không tự thêm
theo dõi, hạ tầng, thay quyền/cổng hoặc phát hành chỉ vì tài liệu này.

Từ 10 PR tương đương tiếp theo, bổ sung vào đo lường 2c.8: thời gian tới lỗi
đầu, lỗi lọt sau merge/phát hành, số vòng lặp cùng nguyên nhân, lỗi dễ quyết
định sai/chặn việc, số bước và thời gian tới hành động đúng, mutant sống
chưa giải thích, phút runner và lượt model thực tế. Ghi nguồn, nhóm rủi ro,
thiếu dữ liệu. Không dùng tổng ca xanh, số commit/comment làm KPI chất
lượng. Chỉ ghi cải thiện khi có so sánh thực; không đánh đổi cổng để nhanh.
Thử thành phần dùng chung phòng lỗi và ca tự động ổn định trên một luồng
rủi ro trước khi mở rộng bằng PR riêng, không tự thay hàng loạt màn.
