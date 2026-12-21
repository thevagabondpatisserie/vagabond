# Bộ tin vận hành theo vị trí: luật chung

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code. Anh Việt giao 21/12: làm bộ tin vận hành cho từng vị trí theo khuôn đã duyệt cho Sales, mở issue, mời Codex góp ý, rồi chốt một phương án cho tất cả.

| Tệp | Vị trí |
|---|---|
| [01-sales.md](01-sales.md) | Sales, shipper (kèm link theo dõi đơn cho khách) |
| [02-ke-toan-truong.md](02-ke-toan-truong.md) | Kế toán trưởng (công nợ, tiền, hoá đơn, giá sỉ) |
| [03-ke-toan-gia-thanh.md](03-ke-toan-gia-thanh.md) | Kế toán sản xuất, giá thành (mã món, công thức, giá vốn, hao hụt) |
| [04-thu-mua.md](04-thu-mua.md) | Thu mua |
| [05-giam-doc.md](05-giam-doc.md) | Giám đốc |
| [06-kho.md](06-kho.md) | Kho |

## Bảy luật áp cho mọi bộ

1. **Gửi Zalo riêng đúng người giữ việc** (anh chốt 21/12). Không tích nhóm. Đường gửi dùng lại `zalo_rieng` (người đã nối là một nơi nhận), thêm khả năng gửi tới MỘT người cụ thể thay vì cả bộ phận.
2. **Người giữ việc** tính theo thứ tự: (a) người đã đụng hồ sơ ở bước trước, đúng vai của bước kế tiếp (ví dụ kế toán đã kiểm hồ sơ nhận tin "chờ chuyển tiền"); (b) người lập khi hồ sơ quay về người lập (trả lại, đã xong); (c) người giữ mảng khai trong Cài đặt của bộ phận (ô chọn người, có thể nhiều người); (d) ô trống thì cả bộ phận như hiện nay. Không bao giờ để tin rơi mất.
3. **Một tin, một link, đúng bản ghi**: `https://app.thevagabondpatisserie.com/<màn>?mo=<mã>`. Tin gộp nhiều dòng mở danh sách đúng những dòng đó (`?ds=`). Không mở Desk, không mở màn chung, không mở trang chủ. Chưa đăng nhập thì đăng nhập xong quay lại đúng link (đã có `vgbGhiDich`).
4. **Nút của bước hiện tại nằm đầu màn**. Hồ sơ đã sang bước khác thì màn ghi "Đã được X xử lý lúc HH:MM", không hiện nút cũ. Mở link chỉ để xem, không tự duyệt.
5. **Đổi trạng thái là lúc báo**: mỗi lần hồ sơ đổi bước, người giữ bước kế tiếp nhận tin; người lập nhận tin khi bị trả lại và khi xong. Tin "đã xong" mà không còn việc cho ai thì vào bản tin gộp (22:00), không báo từng phiếu.
6. **Bậc nhắc** (anh chốt 14/12): tới hạn nhắc người giữ việc, quá 1 ngày lên quản lý bộ phận, quá 3 ngày lên giám đốc. Hạn chỉ ghi khi có căn cứ.
7. **Giữ luật cũ**: khuôn ✅ VIỆC CẦN LÀM / 🚨 CẢNH BÁO / 📊 BẢN TIN; giờ gộp kho 06:00, kế toán 09:00, nhật ký 22:00; giờ im 22:00 tới 06:00 (cảnh báo khẩn vẫn đi); máy đọc lại ngay trước khi gửi, việc đã xong thì bỏ tin; tin cho người ngoài kế toán và giám đốc không mang số tiền đơn khách; không tin đính chính.

## Phần làm chung (một lần cho mọi bộ)

- `kenh_zalo.bao(..., nguoi_giu=[user])`: có người giữ thì chỉ gửi Zalo riêng của người đó (chưa nối thì chuông app, rồi lùi về người giữ mảng).
- Bảng "người giữ mảng" theo bộ phận trong Cài đặt (ô chọn người có tìm, lấy danh sách người theo Phòng ban của phân hệ Nhân sự).
- `?mo=` cho các màn còn thiếu (danh sách ở mục cuối từng bộ) và "nút theo bước lên đầu".
- `lien_ket_app` giữ mã bản ghi khi đổi link Desk sang app (hiện chỉ phiếu điều chuyển giữ mã, còn lại mở màn chung).

## Chỗ hở chung tìm thấy khi rà

- `lien_ket_app.BANG` đổi link Desk sang màn app nhưng mất mã phiếu (đơn mua, phiếu nhập, kiểm kê, yêu cầu, lệnh sản xuất, thanh toán đều mở màn chung).
- Hồ sơ thanh toán trên app (`ho_so_tt.duyet`) không gửi tin ở bước nào.
- Zalo riêng gửi mọi tin của bộ phận cho mọi người trong bộ phận; Kế toán trưởng và Kế toán giá thành cùng phòng nên nhận lẫn tin của nhau.
- Phiếu biến động nhân sự vẫn gửi bộ phận Nhân sự, trong khi anh đã chốt 16/12 bỏ Phòng Nhân sự.

## Phương án cuối

Chờ góp ý Codex và anh chọn trên từng bộ. Bản chốt ghi ở mục này.
