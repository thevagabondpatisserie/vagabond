# Rút kinh nghiệm các lỗi 31/12/2026 tới 02/01/2027

Anh Việt 02/01/2027: "sai nhiều thế, bây giờ lại tổng hợp lại đi để anh biết là instruction hay là cập nhật skill hay là làm sao để rút kinh nghiệm. Bàn với Codex."

## Trả lời ngắn

Phần lớn lỗi không phải do thiếu luật. Luật đã ghi rồi mà vẫn làm ngược, vì chỉ ghi bằng chữ: sổ luật đã chốt dài hơn 180 KB, instruction gần đầy, không phiên nào đọc hết. Viết thêm chữ thì lần sau vẫn sai.

| Cách chữa | Dùng cho | Vai trò |
|---|---|---|
| Máy kiểm tự động | Luật có thể kiểm bằng mã | Chính |
| Instruction | Thói quen làm việc: kiểm trước khi báo, tìm chỗ cũ khi có luật mới | Ba câu, thay chỗ cũ, không dài thêm |
| Skill | Việc chuyên môn không nằm trong mã: nhắn tin, kế toán | Cập nhật ba skill đang có, không tạo skill mới |

## Bốn nguyên nhân

### 1. Luật đã chốt mà vẫn làm ngược
- Chữ gửi khách ghi "tiệm": nhắc 27/12, lại gặp 31/12.
- Phép kiểm giữ hoá đơn không cho xuất: nhắc 23/12, lại gặp 02/01.
- Số đếm hằng ngày phải chờ người nhận: nhắc 26/12, lại gặp 01/01.
- Phiếu đã duyệt vẫn nằm ở màn người duyệt; bán thành phẩm đã cân đủ vẫn đòi cân.

Gốc: khi có luật mới, chỉ sửa đúng chỗ anh chỉ, không tìm những chỗ cũ đang làm ngược, và không có máy giữ.

Chữa: máy kiểm (phần dưới).

### 2. Kết luận khi chưa nhìn đủ
- Báo còn 0 vì chỉ tìm một mã, bỏ mã thay thế.
- Báo đã soát hết đơn sót trong khi máy chỉ soát một khoảng ngày ngắn.
- Giá vốn một món báo ba lần ra ba số.
- Số 0 lúc đếm tủ bị hiểu là hết hàng, trang web ngừng bán trong khi kho còn.

Chữa: instruction (trước khi báo số) và loại 18 trong sổ mẫu lỗi để người rà hỏi đúng câu. Một phần có thể viết thành ca kiểm theo từng màn.

### 3. Đẩy việc cho người, tin dài
- Tin nhóm nhiều dòng rối, nhắn lúc bộ phận nghỉ, nhờ người đi kiểm điều máy tự tra được.

Chữa: skill nhắn tin và skill chánh văn phòng. Máy không chấm được giọng văn.

### 4. Màn khó dùng và lỗi lọt lên app
- Màn nhiều số, nhiều việc nên ghi nhầm; phiếu làm món in lại món đã ra.

Chữa: cổng giao diện đang có, cộng PR #1473 của Codex (phòng nhầm từ thiết kế). Không viết luật mới trùng với PR đó.

## Số liệu

- Bốn ngày 30/12 tới 02/01: Codex góp ý khoảng 470 chỗ trên 159 PR. Loại gặp nhiều nhất theo đếm từ khoá (ước lượng): một con số tính ở nhiều nơi, hai người thao tác cùng lúc, đọc thiếu dữ liệu.
- Issue #1120 có 143 đề xuất mẫu lỗi, nhưng trước PR này sổ chạy được chỉ có 3 mẫu. Bài học được viết ra mà chưa thành phép kiểm.

## Đã làm trong PR này

1. Năm luật hay bị làm ngược thành mẫu chạy được, ML-004 tới ML-008, phủ mọi tệp đang đọc nguồn luật đó (có ca giữ). Sửa tệp thuộc mảng nào thì máy in đúng luật của mảng đó và chạy ca. CI thử đưa lỗi cũ trở lại, ca phải đỏ.
2. Chốt chặn C14: luật mới ghi vào sổ phải kèm dòng "Chỗ cũ" (đã tìm chỗ đang làm ngược chưa) và "Máy giữ" (ca nào giữ luật). Luật đã phải nhắc lại thì bắt buộc có ca, tên ca phải có thật. Cảnh báo tới 07/01, chặn từ 08/01/2027.
3. Sổ mẫu lỗi thêm loại 17 (làm ngược luật đã chốt) và loại 18 (kết luận khi chưa nhìn đủ).

Máy chưa giữ được: giọng văn, độ dài tin, màn đẹp hay xấu, con số báo miệng trong chat. Những điều này vẫn phải dựa vào instruction và skill. C14 chỉ buộc ghi đã tìm chỗ cũ, không chứng minh được là tìm đủ; người rà phải hỏi.

## Câu đề nghị cho instruction (thay điều 7 mục A0)

> 7. Trước khi báo một con số, hay nói hết, còn 0, đã xong: nói rõ đã nhìn tới đâu, tính cả mã thay thế và ngày cũ, đối chiếu nguồn thứ hai. Chưa đủ thì gọi là tạm tính. Luật mới của anh thì tìm và sửa luôn chỗ cũ đang làm ngược. Trước khi nhắn hay giao việc cho ai: máy tự làm được không, người đó hôm nay có đi làm không.

## Việc tiếp theo

- Mỗi tuần chọn vài đề xuất trong #1120 đã có ca trên main để đưa vào sổ, ưu tiên loại lặp nhiều nhất.
- Sau hai tuần đếm lại: số lần anh phải nhắc lại luật cũ, và số góp ý của Codex thuộc loại đã có trong sổ. Không giảm thì cách này chưa đúng, phải đổi.
