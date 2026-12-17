# Pâtisserie University, nét sáp xanh và nâu

Ảnh xin duyệt, chưa gắn vào app. Số liệu trong màn là số mẫu, có ba câu chơi thử.
Cùng bộ tranh với Góc tĩnh: xanh cobalt `#0A35F5`, nâu đất `#6B3A1C`, trắng phấn, nền giấy `#FAF7F0`.

Nhân vật dẫn đường là con cú, đại diện cho trí tuệ: điềm tĩnh, hơi nghiêm, ít nói.

| Ảnh | Màn |
|---|---|
| `pu-1.png` | Ba bộ đề Dễ, Vừa, Khó, chuỗi 12 ca |
| `pu-2.png` | Kéo bánh kem vào đúng tủ |
| `pu-3.png` | Trả lời đúng |
| `pu-4.png` | Câu ôn về thương hiệu |
| `pu-5.png` | Tiếng Anh ngành bánh |
| `pu-6.png` | Xong lượt, chuỗi 13 ca |

Chương trình học: [chuong-trinh-hoc.md](chuong-trinh-hoc.md).

Mở `nguon/index.html` để bấm thử. Cú chỉ có ở đây, màn gõ mõ và lần chuỗi không có cú.
Logo tiệm nằm ở hàng trên cùng mỗi màn, dùng tệp có sẵn `vagabond/public/web_order/logo-trang.png`.

Hai dáng cú để dành cho màn chưa dựng: `cu-nghi.webp` khi trả lời chưa đúng, `cu-cho.webp` khi chưa có câu hỏi.
Cú, bánh, đồ quầy, chữ số to và tiêu đề do Codex vẽ bằng công cụ tạo ảnh, cùng cách với bộ Góc tĩnh. Tiêu đề là ảnh vẽ riêng cho các câu mẫu;
làm thật thì cần một phông chữ sáp vẽ từ cùng kiểu này để câu nào cũng hiện được.
Tranh tham khảo không nằm trong repo.

Chụp lại và thử thao tác: `PU_CHROMIUM=/duong/dan/chromium node nguon/chup.cjs`.
