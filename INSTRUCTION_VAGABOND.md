## Phân công và báo review ngay (anh Việt chốt 15/10/2026)

Mục này ưu tiên mọi phân công cũ mâu thuẫn bên dưới và trong tài liệu liên kết.
Codex rà PR; anh Việt nhận kết luận rồi giao Claude sửa và làm tiếp. Codex
không tự chuyển từ review sang sửa hoặc gọi vòng review trả qua lại, trừ khi
anh Việt giao rõ. Quyền merge/deploy vẫn theo lệnh riêng và đủ cổng.

Ngay khi kết thúc mỗi vòng rà, trước khi chuyển việc hoặc kết thúc phiên:
- Đăng kết luận trên đúng PR, ghi full SHA đã rà, đạt/chưa đạt, finding còn
  lại, link bằng chứng và người cần làm tiếp. CI/bench xanh không thay review.
- Dùng `[BỊ CHẶN]` khi còn finding chặn; dùng `[CẦN DUYỆT]` khi rà đạt và cần
  anh giao bước tiếp. Không gọi review xong là `[ĐÃ SỬA XONG]`.
- Kèm đúng một khối `telegram-tomtat`: nói rõ kết luận bằng lời nghiệp vụ và
  "Anh Việt giao Claude làm tiếp" cùng việc cụ thể. Gửi ngay cả khi chưa đạt;
  không chờ Claude, bản phát hành, merge hoặc deploy mới báo.
- Kiểm workflow Telegram và biên nhận `message_id` của đúng comment. Hễ chưa
  có biên nhận cho đúng comment đó thì dispatch `telegram.yml` chế độ
  `doi-soat`, kể cả khi đã có lượt chạy xong và báo thành công: lượt đó có thể
  không thu được gì vì một lượt khác vừa đẩy con trỏ dưới 180 giây trước
  (Codex #478). Cơ chế chống trùng sẵn có lo phần gửi lặp; không gửi tay lặp
  hoặc đợi lịch 15 phút.
- Chỉ báo đã gửi khi có biên nhận. Nếu gửi lỗi, báo trực tiếp anh kèm link
  kết luận và lỗi gửi. Không coi biên nhận là anh đã đọc hoặc đã duyệt.

# Instruction chung: Codex và Claude trên GitHub

Hiệu lực 12/10/2026 theo yêu cầu trực tiếp của anh Việt. Đây là cửa vào chung
cho desktop, CLI và cloud trong repository. Các quy tắc nghiệp vụ và cổng kiểm
vẫn ở [instruction nghiệp vụ](tai_lieu/INSTRUCTION_VAGABOND.md),
[AGENTS](AGENTS.md) và [quy tắc vận hành](docs/van-hanh-agent/van-hanh-chung.md).
Mục cũ mâu thuẫn về model, rebase nhánh chung hoặc bàn giao cloud được thay
bằng tài liệu này. Chỉ dẫn trực tiếp mới nhất của anh Việt có ưu tiên cao hơn.
Không chép dữ liệu riêng, bí mật hay nhật ký toàn máy vào repository.

## 1. Phân vai và đầu việc

Claude viết code, kiểm thử, sửa qua review, tích hợp nhánh và đẩy bản sửa.
Codex rà độc lập (anh Việt chốt 15/10, xác nhận 22/11/2026). Đoạn dưới còn ghi
"Codex sửa, mời Claude rà" thì hiểu theo phân vai này. Mỗi phạm vi một owner; không sửa chồng.
Đọc comment cấp PR mới nhất và review chưa xử lý trước khi bắt đầu.
Lệnh review chỉ rà; lệnh sửa mới giao thay đổi. Không tự tạo PR trùng cho cùng
việc chỉ vì cloud không push được. Tiếp tục đúng nhánh PR đang được giao.
Quyền push không thay quyền merge/deploy, cổng kiểm hay quyền sửa dữ liệu thật.

## 2. Kiểm kết nối ngay đầu phiên

1. Đọc AGENTS, tài liệu nghiệp vụ liên quan và PR hiện tại. Ghi nhánh, owner,
   base SHA và head SHA remote. Giữ thay đổi chưa commit của phiên khác.
2. Kiểm remote đúng `thevagabondpatisserie/vagabond`, khả năng đọc GitHub và
   credential sẵn có của môi trường. Không in token/cookie vào log hoặc comment.
3. `git fetch origin`, đọc origin/main và head nhánh PR. Nếu origin thiếu,
   chỉ thêm URL khi đã xác minh repo đích từ PR; không suy fetch được là push được.
4. Khi nhánh chung cần cập nhật nền, merge main/nhánh được giao; không rebase
   lịch sử đã công bố, không force push. Nếu hai phiên sửa cùng hàm hoặc có
   xung đột logic, dừng phần xung đột, báo rõ hai thay đổi và thống nhất với
   owner trước khi giải quyết; không tự chọn một bên. Chỉ tự gộp xung đột
   phiên bản/patch hoặc tệp sinh tự động không đổi logic: giữ lịch sử patch,
   lấy phiên bản hợp lệ cao hơn, dựng lại app_bep.js từ bep/.

Không tự đổi sandbox, chính sách mạng, scope token hay nhét credential vào repo.
Instruction không cấp thêm quyền GitHub và không tự khởi chạy desktop.

## 3. Kết thúc sửa phải có bản trên GitHub

Trong phạm vi được giao, Codex chủ động làm đủ: sửa -> kiểm -> commit -> push
lên nhánh PR -> đọc lại SHA remote -> bàn giao cho Claude. Không dừng ở
commit local hoặc nút đề xuất tạo PR nếu đã có công cụ push hợp lệ.

Trước push, fetch lại cả main và nhánh đích; nếu có người đẩy mới thì tích hợp
và kiểm lại thay đổi liên quan. Push bình thường, không ghi đè nhánh người khác.
Xác minh SHA bằng `git ls-remote origin refs/heads/<nhanh>` hoặc API PR. Push
mất phản hồi thì đọc remote trước khi thử lại. Không báo đã đẩy từ log local.
Nếu được giao PR mới: push nhánh `codex/...`, mở đúng một PR và lưu link.

Kiểm local/CI/bench/review/merge/deploy/migrate/live là các trạng thái riêng.
`[ĐÃ SỬA XONG]` chỉ dùng khi bản sửa đúng phạm vi đã lên remote và kiểm bắt buộc
cho vòng sửa đã đạt; nếu bench đang chạy, ghi `[ĐÃ ĐẨY - CHỜ KIỂM]`. Không nhận
sẵn sàng deploy chỉ từ tổng ca local hoặc check workflow Claude màu xanh.

## 4. Khi cloud không có quyền push

Hoàn tất phần có thể kiểm, giữ commit và diff đầy đủ, rồi đăng `[BỊ CHẶN]` trên
PR nếu công cụ cho phép. Bàn giao một lần, có đủ:

- Repo, PR, nhánh đích, base SHA, head remote đã đọc và commit local đầy đủ.
- Link/task ID cloud, đường dẫn artifact hoặc patch đầy đủ có thể lấy lại;
  danh sách file, kết quả kiểm và lỗi push đã che bí mật.
- Phần chưa xong, owner tiếp nhận, câu rõ: “Bản sửa còn ở cloud, chưa lên GitHub”.

Nếu không đăng comment được, trả cùng gói bàn giao trong chat. Không giả nhận
đã ping Claude. Không mở nhiều task/PR để né lỗi quyền.

Khi phiên desktop đang được giao việc nhận gói này, tự lấy diff bằng công cụ
cloud hỗ trợ, so base và nhánh hiện tại, tránh áp lại cùng bản sửa; kiểm diff
và chạy cổng phù hợp rồi push đúng PR. Bản cloud có merge nhiều nhánh thì giữ
ancestry bằng merge các nhánh thật, chỉ áp phần sửa còn thiếu. Không chép lại
code theo lời tóm tắt nếu còn lấy được diff. Xác minh SHA remote rồi mới báo.
Quy trình này cần một phiên thực sự được khởi chạy; không hứa tự thức cả đêm.

## 5. Model và effort

Mặc định dự án: `gpt-6-astra`, `model_reasoning_effort = "medium"` trong
[.codex/config.toml](.codex/config.toml). Profile erp-standard cũng là medium;
profile erp-risk high giữ cho phạm vi rủi ro đã được duyệt. Không bật Fast Mode.

Runtime phải hỗ trợ và nạp cấu hình dự án. CLI có thể chọn tường minh:

```sh
codex --model gpt-6-astra -c 'model_reasoning_effort="medium"'
```

Xác minh model/effort bằng metadata phiên hoặc /status, không bằng lời nhắc.
Bot tích hợp GitHub và cloud có thể dùng cấu hình dịch vụ riêng; sửa Markdown
hoặc TOML không chứng minh chúng đã chuyển model. Nếu không chọn được model
ở môi trường đó, ghi rõ giới hạn, không tự đổi sang model khác hay nhận đã đổi.
Nguồn: [OpenAI config reference](https://developers.openai.com/codex/config-reference).

## 6. Bàn giao cho Claude và Telegram

Một comment trên đúng PR, không đẩy anh Việt thành người chuyển thông tin.
Mời review khi có delta mới và còn lượt theo quy tắc chung:

```text
[ĐÃ ĐẨY - CHỜ KIỂM]
@claude review delta <FULL_HEAD_SHA>
Base: <FULL_BASE_SHA>
Previous: <FULL_PREVIOUS_REVIEWED_SHA>
Scope: <việc đã sửa, PR gộp nếu có, phần còn thiếu>
Evidence: <kiểm đã chạy, chưa chạy, link CI/bench và xác minh remote>
Không merge, không deploy, mời Claude rà.
<!-- telegram-tomtat {"tom_tat":"Kết quả dễ hiểu","tiep_theo":"Ai làm bước gì tiếp"} -->
```

Review lần đầu dùng `@claude review <FULL_HEAD_SHA>`, bỏ Previous. Không giả
mốc đã review; không tag ở comment chỉ báo trạng thái. Findings có bằng chứng
mới thì Claude giao sửa trên PR, Codex tiếp tục vòng sửa đúng nhánh. Không tự
mở lịch polling hoặc gửi lặp cùng head/base. Telegram gửi được phải có biên
nhận riêng; comment có khối tóm tắt chưa chứng minh người dùng đã nhận tin.

Cuối phiên ghi bài học tái sử dụng vào docs/bai-hoc-su-co.md, nhật ký local
nếu có workspace. Cloud không thấy nhật ký máy Mac thì dùng PR làm bàn giao,
không tự tạo database hoặc giả nhận đã ghi trên máy.
