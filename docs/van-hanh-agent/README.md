> Quy trình nhận việc, push cloud/desktop và Astra medium: [Instruction chung](../../INSTRUCTION_VAGABOND.md), hiệu lực 12/10/2026.

# Tra cứu công việc cho Codex và Claude

Áp dụng cloud và local, theo Issue #294. Đây là quy trình lưu bàn giao, không
phải worker hay bằng chứng automation đã bật. Codex làm chính, Claude review.

Quy tắc mới: [tiết kiệm token và mẫu tag](tiet-kiem-token.md). Tái dùng mốc
đã kiểm theo SHA; chỉ lấy delta khi có sự kiện mới, không đọc lại từ đầu.

## Đọc trước khi làm

1. Đọc AGENTS.md, instruction hiện hành và mục lục này. Claude đọc thêm
   CLAUDE.md. Không dựa vào ký ức của phiên trước để xác nhận trạng thái.
2. Đọc issue/PR và comment mới trực tiếp trên GitHub, xác minh branch/SHA,
   owner/phạm vi đang claim. Issue là nguồn trạng thái hiện hành; ghi chú
   trong git có thể cũ. Không sửa chồng người đang làm cùng phạm vi.
3. Fetch main và đúng nhánh PR, chuyển sang checkout của PR trước khi đọc
   bàn giao. Thiếu remote/quyền/mạng phải ghi blocked; không nhận commit
   chỉ có ở runner là đã đẩy lên PR.
4. Tìm `cong-viec/issue-N.md` trên checkout vừa đồng bộ, rồi dùng rg tìm từ
   khóa trong docs và docs/bai-hoc-su-co.md. Chỉ mở nguồn liên quan, không
   nạp mọi nhật ký. Nếu đã đọc trước fetch, đọc lại sau khi chuyển nhánh.

## Đẩy code và bàn giao

Anh Việt chốt 12/10/2026: bản sửa làm xong phải được tự đẩy ngay lên nhánh
GitHub của PR, không chờ nhắc. Bàn giao chỉ có hiệu lực khi SHA đã hiện trên
GitHub. Codex cloud không có quyền đẩy phải đăng comment dòng đầu `[BỊ CHẶN]`
kèm `telegram-tomtat` ghi rõ "bản sửa nằm ở cloud, chưa lên GitHub", tuyệt đối
không báo đã xong. Codex local thấy bản cloud chưa đẩy phải tự lấy nguyên diff,
kiểm và đẩy lên nhánh PR mà không chờ anh Việt chuyển việc lần nữa.

## Ghi trước khi kết thúc lượt có thay đổi thực chất

- Bản `cong-viec/issue-N.md` thay mẫu `vgb-control-tower/templates/handoff.md`
  cho bàn giao agent; control tower vẫn dùng cho claim/preflight/lock.
- Chỉ owner đang claim issue sửa bản bàn giao, trên nhánh PR đã claim.
  Bên khác gửi bổ sung bằng comment trên PR kèm SHA; owner gộp ở lượt sau.
- Một tệp ngắn cho mỗi issue theo mau-ban-giao.md, nằm trong PR của việc đó.
  Cập nhật tệp hiện có; không tạo tệp theo từng tin nhắn hay từng lần poll.
- Ghi nguyên nhân đã chứng minh, quyết định/phạm vi anh Việt duyệt, code đã
  làm, kiểm trên SHA nào, finding còn mở, owner và bước tiếp. Chưa kiểm phải
  ghi rõ. Bài học tái sử dụng đưa vào docs/bai-hoc-su-co.md, tránh chép trùng.
- Ghi SHA code đã kiểm. Nếu ghi chú được commit sau code, ghi rõ commit chỉ
  thay tài liệu; link CI cuối trên PR là bằng chứng cho SHA cuối, không đoán.
- Trên PR đăng link bàn giao và bằng chứng mới. Chỉ gọi Claude khi có phần
  cần review; không tag chỉ để báo đã cập nhật ghi chú. Không tạo commit rỗng
  hoặc commit tài liệu sau mỗi lượt không có thay đổi.
- Cloud không truy cập nhật ký trên Mac: bản repo là bàn giao dùng chung,
  không được nhận đã ghi nhật ký local. Phiên local ghi nhật ký máy theo
  instruction; không đồng bộ nguyên transcript vào repo.

## Mục lục

- [Issue 758: Kiểm bánh khi lịch giao sỉ chốt muộn](cong-viec/issue-758.md)

- [Phát hành gom v594](cong-viec/phat-hanh-594.md)

- [Issue470: web Vue, GĐ2 đang làm](cong-viec/issue-470.md)

- [Đối chiếu công nợ 30/09: phương án chờ review](cong-viec/doi-chieu-cong-no-20260930.md)
- [PR389: mã kế toán và liên kết sổ HĐĐT](cong-viec/pr-389.md)

- [Issue287: Telegram](cong-viec/issue-287.md)

- [Issue 206: lô và giá vốn sản xuất](cong-viec/issue-206.md)

- [Issue 294: cloud và lưu bàn giao](cong-viec/issue-294.md)
- [Issue 296: lưu đơn và thư NCC](cong-viec/issue-296.md)
- [Issue 380: công nợ đã trả vẫn hiện, sổ đơn tặng, công cụ danh sách chung](cong-viec/issue-380.md)
- [Mẫu bàn giao](mau-ban-giao.md)
- [Luồng cloud cần nghiệm thu](luong-cloud.md)

Thêm một dòng mục lục khi có issue mới. Mỗi tệp công việc mục tiêu dưới 8 KB;
đây là quy ước, chưa có cổng máy giới hạn. Giữ kết luận cuối và các mốc còn
cần dùng; lịch sử git/Issue/PR giữ diễn biến, không nhân bản mọi comment.

## Dung lượng và dữ liệu

Không đưa transcript, dump DB, cache, log dài, ảnh/base64 hay secret vào git.
Log thử dùng Actions artifact có hạn giữ; ghi run ID, SHA và kết luận tối
thiểu vào PR để vẫn hiểu khi artifact hết hạn. Tệp nghiệp vụ cần giữ dài
hạn đặt ở Drive được phân quyền theo yêu cầu, không tự chia sẻ công khai.

Mốc main 948952b: 47 tệp Markdown, 356000 byte tổng nội dung hiện tại, không
phải kích thước toàn lịch sử git hoặc hạn mức GitHub. Ví dụ 1000 bản ghi 8 KB
là khoảng 8 MB nội dung, chưa tính lịch sử. Chưa cần VPS riêng cho ghi chú.
Xóa tệp ở commit mới không xóa dung lượng khỏi lịch sử git; tránh đưa tệp
lớn vào từ đầu. Không tự rewrite lịch sử hoặc xóa bằng chứng để giảm dung lượng.

Đọc chọn lọc giảm token; ghi Markdown không tự huấn luyện lại model. Hiệu
quả phụ thuộc lượt sau thực sự đọc, xác minh và dùng bài học đúng phạm vi.

- [Issue303: Gelatine Mass phantom](cong-viec/issue-303.md)

- [Issue 300: nền chung và lịch sử thành viên](cong-viec/issue-300.md)

- [Issue 301: đặt bàn và Lark FOH](cong-viec/issue-301.md)

- [Issue 308: lô cảnh báo của mã thay thế](cong-viec/issue-308.md)

- [Issue 307: BTP hạch toán 1552 theo ô Chặng](cong-viec/issue-307.md)

- [Issue322: nhãn SePay và nội dung TTNB](cong-viec/issue-322.md)
- [Issue 252: nối phiếu nhập](cong-viec/issue-252.md)
- [Issue 325: phạm vi SePay thủ công](cong-viec/issue-325.md)
- [Issue 332: đổi mã giữ tiền hóa đơn nguồn](cong-viec/issue-332.md)

Quy tắc hiện hành: [sáu thay đổi](van-hanh-chung.md).

- [Issue342: tiến trình phiếu và dấu duyệt](cong-viec/issue-342.md)

- [Công nợ NCC: màn lọc và khoản đã trả trước ERP](cong-viec/cong-no-ncc-20261001.md) (#391, Codex code, chờ review).

- [Issue420: đối soát vendor, email và tải tay](cong-viec/issue-420.md)
- [PR461: ưu đãi website từ ERP](cong-viec/pr-461.md)

- [PR462: gom web Vue, ưu đãi và ca kiểm tồn](cong-viec/pr-462.md)
- [PR590: ảnh fixture tự động và luật đẩy code](cong-viec/pr-590.md)
- [Issue463: kiểm tồn, còn thiếu ca nghiệm thu](cong-viec/issue-463-kiem-dong-bo-ton-banh.md)
- [PR v590: ba lỗi sau deploy v589](cong-viec/pr-590.md)
