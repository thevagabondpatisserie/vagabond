# Đề xuất: App AI tự do trong Vagabond Atelier (Đợt 2)

Tài liệu bàn hướng, CHƯA code. Anh Việt muốn Claude và Codex thống nhất hướng rồi anh duyệt trước khi mở PR code.

## Tóm tắt nghiệp vụ

- Vấn đề: Atelier hiện chỉ có 2 loại app dựng sẵn (So giá nhà cung cấp, Theo dõi giá), cả hai đọc giá mua nên bắt chọn một mặt hàng trong danh mục. Câu "Đầu mỗi tháng tìm nguồn trái cây theo mùa ở TP HCM và Đà Lạt..." bị nhét vào So giá rồi đòi chọn mặt hàng: đây là lỗi định tuyến.
- Anh muốn: nhân viên tự làm app bằng lời như danh sách app nội bộ của các công ty lớn (bình luận tài chính, rà trang, trò chơi huấn luyện, trợ lý tự kiểm...). Anh đã chọn hướng "App AI tự do" ngày 19/12.
- Hướng: thêm loại app thứ ba "App AI". Một app AI = lời dặn + công cụ chỉ đọc được bật + lịch chạy + nơi nhận kết quả + trần tiền AI. Kết quả luôn là bản nháp, người duyệt mới thành việc.
- Anh cần quyết: trần tiền AI (mục 6), có cho gửi dữ liệu nội bộ (tồn, doanh số, giá mua) sang Anthropic không (mục 7).

## 1. Định tuyến câu (sửa lỗi)

Trợ lý tạo app (`atelier.hieu_cau`, `atelier_core.doc_cau`) chia câu theo thứ tự:

1. Câu có mặt hàng khớp danh mục và ý so giá / theo dõi giá: giữ đường cũ (So giá, Theo dõi giá).
2. Câu xin tìm nhà cung cấp cho MỘT mặt hàng có trong danh mục: đường Tìm nhà cung cấp sỉ (v908).
3. Mọi câu xin tạo app còn lại: App AI. Không bao giờ đòi chọn mặt hàng nữa.

Đọc câu vẫn bằng luật trong hệ thống ở bước định tuyến (không gửi câu ra ngoài khi người chưa bấm Tạo). Ca kiểm: câu trái cây theo mùa phải ra App AI, câu "so giá bơ lạt 48 kg" vẫn ra So giá.

## 2. Bản xem trước App AI

Một màn, các phần (đúng như ảnh duyệt):

- Tên app (máy đặt, sửa được), Lời dặn (câu gốc, sửa được).
- AI được đọc (chỉ đọc), chip bật tắt: Danh mục mặt hàng, Nhà cung cấp, Báo giá, Tồn kho, Doanh số, Sổ tay, Tìm trên mạng. Chỉ hiện chip người tạo có quyền đọc.
- Chạy khi nào: Khi bấm nút, Mỗi sáng, Mỗi tuần, Ngày 1 hằng tháng.
- Kết quả gửi về: Trang kết quả (luôn bật), Việc cần làm, Zalo nhóm bộ phận (nhóm nội bộ đã khai).
- Tiền AI: ước mỗi lần chạy, trần mỗi tháng.
- Nút Chạy thử (chạy ngay, kết quả không gửi ai ngoài người tạo) và Lưu app.

## 3. Công cụ chỉ đọc (client tools, chạy trong Frappe)

Mỗi chip là một công cụ Python trả JSON gọn, có trần số dòng, KHÔNG ghi gì:

| Công cụ | Đọc | Quyền kiểm |
|---|---|---|
| `doc_mat_hang` | tên, nhóm, đơn vị, ảnh | đọc Item |
| `doc_ncc` | tên, nhóm, mặt hàng hay mua | đọc Supplier |
| `doc_bao_gia` | báo giá NCC, giá mua một nguồn `gia_mua` | quyền Thu mua |
| `doc_ton` | tồn theo kho, mức đặt lại | đọc Bin theo kho được xem |
| `doc_doanh_so` | số bán theo món, ngày, điểm bán | quyền xem báo cáo bán |
| `doc_so_tay` | mục sổ tay | ai cũng đọc |
| `web_search` | tìm trên mạng (công cụ máy chủ Anthropic) | bật mới có |

Quyền và phạm vi (kho, điểm bán) kiểm theo NGƯỜI CHẠY tại lúc chạy, không theo lúc lưu. App chạy theo lịch thì người chạy là chủ app; chủ app mất quyền thì công cụ đó trả "không có quyền", app báo chủ.

Tìm trên mạng và đọc dữ liệu nội bộ KHÔNG nằm chung một ngữ cảnh AI (góp ý Codex vòng 1), để trang web độc không dụ được AI đưa số nội bộ vào câu tìm:

- Bước 1, tìm web: AI chỉ có `web_search` và lời dặn (cộng tên mặt hàng, khu vực như đường Tìm nhà cung cấp sỉ hiện nay). Không có công cụ nội bộ.
- Bước 2, đọc nội bộ: AI có các công cụ nội bộ, nhận kết quả bước 1 dưới dạng chữ đã lọc, KHÔNG có `web_search`, không có công cụ gửi ra ngoài.
- Link trên trang kết quả chỉ lấy từ link mà web_search trả về (máy đối chiếu), không lấy link do AI tự viết, để không có link mang số nội bộ.

## 4. Vòng chạy

- Chạy nền (`frappe.enqueue`), không chạy trong yêu cầu của người dùng. "Đã xếp" khác "đã xong": trang kết quả hiện Đang chạy.
- Mỗi bước tối đa 8 lượt gọi, thời gian tối đa 3 phút, `mo_hinh_ai.goi(..., viec="atelier_app")` để dùng chung ô chọn mô hình, trần chi theo ngày và cách xử hết số dư sẵn có.
- Mỗi lần chạy là một bản ghi mới (doctype `Vagabond Atelier Lan Chay`: app, kỳ, trạng thái, tiền, nội dung kết quả, nguồn). Khoá `app + kỳ` chống chạy trùng khi lịch và nút bấm đè nhau.
- Lịch: một job mỗi giờ quét app tới hạn, trần số app mỗi lượt, app không xử kịp để lượt sau, không chặn app mới.

## 5. Kết quả là bản nháp

- Trang kết quả: phần chữ có cấu trúc (mục, dòng, nguồn có link). AI phải trả JSON theo khuôn, máy vẽ; không cho AI trả HTML.
- Việc cần làm: một dòng nhóm "App AI có kết quả mới" tới chủ app (hoặc bộ phận nếu app đang chia sẻ). Đóng khi người mở trang kết quả.
- Zalo nhóm bộ phận: chỉ tin "có kết quả mới" + link, không chép số, qua đường gom tin Zalo nội bộ sẵn có. Không bao giờ gửi tin ra ngoài tiệm.
- Hành động đề xuất (soạn email xin báo giá, thêm NCC tham khảo) chỉ mở màn sẵn có ở trạng thái nháp; người bấm Gửi / Lưu. Máy không tự gửi email, không tự tạo chứng từ, không ghi sổ.

## 6. Tiền AI

- Mỗi app có trần mỗi tháng (mặc định 50.000 đ), cả tiệm có trần App AI mỗi tháng (mặc định 300.000 đ), Giám đốc đổi trong Cài đặt Vagabond Atelier. Trần chi AI theo ngày sẵn có vẫn áp (trần mềm, không thay được trần này).
- Số ước hiển thị tách khỏi khoản giữ (góp ý Codex vòng 1). Trước MỖI lần gọi AI, máy tính mức tối đa cứng của chính lần gọi đó rồi giữ đúng số đó:
  - token VÀO: đếm toàn bộ yêu cầu (lời dặn, kết quả công cụ, lịch sử các lượt trước) bằng `count_tokens` của Anthropic, tính giá đầu vào đầy đủ, không trừ cache. Mỗi bước có trần ngữ cảnh (ví dụ 60.000 token); kết quả công cụ bị cắt bớt trước khi đưa vào để không vượt trần đó (góp ý Codex vòng 2);
  - token RA: `max_tokens` nhân giá đầu ra;
  - công cụ: `max_uses` của web_search nhân giá mỗi lần tìm.
  Gọi xong ghi số thật theo usage (cùng hàm `chi_phi_ai_thuan.tinh_usd`) và trả phần dư. Không đủ chỗ giữ thì dừng lượt, ghi "tạm dừng vì chạm trần".
- Kiểm và giữ cho CẢ trần app lẫn trần tiệm là một thao tác nguyên tử dưới MỘT khoá chung (`SELECT ... FOR UPDATE` trên một dòng sổ tiền App AI của tháng), số dư tính cả các khoản đang giữ chưa trả. Khoản giữ có hai trạng thái (góp ý Codex vòng 2): "chưa gửi" (chưa gọi Anthropic) thì hết hạn sau 10 phút là trả lại; "đã gửi" (đánh dấu ngay TRƯỚC khi gọi mạng) mà mất kết quả thì KHÔNG tự trả, tính đủ mức đã giữ vào trần tháng và hiện trên sổ tiền là "chưa rõ số thật".
- Chạm trần: app tạm nghỉ tới tháng sau, Việc cần làm báo chủ app.
- Ước mỗi lần chạy: khoảng 3.500 đ với Sonnet 5.5 và 5 lần tìm web (số thật ghi theo usage).

## 7. Dữ liệu gửi ra ngoài (cần anh quyết)

- Tìm nhà cung cấp sỉ hiện chỉ gửi tên mặt hàng + khu vực sang Anthropic.
- App AI bật chip Tồn kho / Doanh số / Báo giá sẽ gửi số nội bộ đó sang Anthropic để AI đọc. Đề xuất: cho phép (Anthropic không dùng dữ liệu API để huấn luyện), nhưng không gửi dữ liệu khách (tên, số điện thoại), không gửi lương, công nợ, số tài khoản. Các công cụ không có đường đọc những bảng đó.
- Nội dung trang web AI đọc được có thể chứa câu dụ AI làm việc khác. Vì mọi công cụ chỉ đọc và kết quả là nháp chờ người duyệt, rủi ro chỉ còn là kết quả sai; trang kết quả luôn ghi nguồn để người kiểm.

## 8. Ai tạo, ai dùng

- Anh đã chọn: Đợt 2 mở tạo app cho mọi bộ phận. Mỗi người chỉ thấy chip công cụ mình có quyền.
- Chia sẻ giữ như v909: chủ app bấm Chia sẻ, cả bộ phận dùng, người khác chỉ chạy và xem kết quả, không sửa.
- Kết quả chạy theo quyền của ai thì chỉ người đó xem (góp ý Codex vòng 1). Chia sẻ app là chia sẻ CÁCH LÀM (lời dặn, công cụ, lịch), không chia sẻ kết quả: người cùng bộ phận bấm Chạy thì máy chạy bằng quyền và phạm vi của chính họ, ra kết quả riêng.
- Lần chạy theo lịch chạy bằng quyền chủ app, kết quả chỉ chủ app thấy; Việc cần làm và Zalo chỉ báo "có kết quả mới" kèm link, không chép số. Mở link vẫn kiểm quyền người mở mỗi lần đọc.
- Muốn cả bộ phận cùng nhận kết quả theo lịch thì để PR sau, khi đã có cách kiểm phạm vi dữ liệu của từng người nhận.

## 9. Chia PR

1. PR A: định tuyến câu (mục 1) + doctype lần chạy + vòng chạy + 3 công cụ đầu (danh mục, NCC, tìm trên mạng) + trang kết quả + trần tiền. App đầu tiên dùng thật: "Nguồn trái cây theo mùa".
2. PR B: công cụ tồn kho, doanh số, sổ tay; Việc cần làm + Zalo nhóm; lịch chạy; mở cho mọi bộ phận.

## Câu hỏi cho người rà

1. Quyền theo người chạy tại lúc chạy và chặn chia sẻ app có công cụ bộ phận không được đọc: đủ chặn lộ dữ liệu chưa?
2. Giữ tiền trước khi gọi bằng khoá Redis theo app có đủ cho loại lỗi 1 (đọc trước khi khoá) không?
3. Có nên ép AI trả JSON theo khuôn (structured output) thay vì chữ tự do để máy vẽ trang kết quả?
4. Có chỗ nào trong repo đã có vòng gọi công cụ (tool loop) để dùng lại thay vì viết mới?
5. Rủi ro nào khác cho hệ thống đang chạy thật (hàng đợi nền, lịch mỗi giờ, giới hạn Frappe Cloud)?
