# Đề xuất: theo dõi bảo trì tủ đông, tủ mát, máy lạnh (16/12/2026)

## Tóm tắt nghiệp vụ
- **Vấn đề:** nhân viên kho đang phụ trách thêm vệ sinh định kỳ, xả đá, gọi thợ sửa máy lạnh, tủ mát, tủ đông. Không có chỗ nào ghi máy nào vệ sinh lần cuối khi nào, máy nào hay hỏng, sửa hết bao nhiêu. Vừa phải thay block nguyên một tủ đông vì dàn quá bẩn, tốn cả chục triệu.
- **Việc cần làm:** có một chỗ để biết máy nào sắp hoặc đã quá hạn vệ sinh, nhắc đúng người, ai cũng báo hỏng được, và cộng được chi phí sửa theo từng máy.
- **Kết quả sẽ thấy:** mỗi sáng Kho thấy "Tủ đông bếp Pastry quá hạn vệ sinh 12 ngày" trong Việc cần làm và tin Zalo; bấm vào chụp ảnh trước, sau là xong. Quản lý xem một màn biết máy nào đang hỏng, máy nào tốn tiền nhất năm nay.
- **Anh cần quyết:** chọn một trong ba hướng dưới đây (khuyên B), và chu kỳ vệ sinh mặc định theo loại máy.

Tài liệu này chỉ để chốt hướng, chưa có code. Theo luật F của project: báo hướng trước khi thêm cấu trúc mới người dùng phải thao tác, chọn cách tối giản nhất.

## App đang có gì (đọc main 3b28b92, v827)
| Phần | Có gì | Dùng được cho bảo trì không |
|---|---|---|
| Tài sản (`tai_san.py`, màn Tài sản) | Kế toán khai TSCĐ, CCDC thành Asset của ERPNext, chạy khấu hao. | Chỉ là sổ kế toán. Không có lịch vệ sinh, không báo hỏng. Nhân viên kho không vào. |
| Asset Maintenance, Asset Repair (lõi ERPNext) | Lịch bảo trì theo Asset, nhóm bảo trì, phiếu sửa có chi phí. | Repo chưa dùng chỗ nào. Chỉ chạy trên Desk tiếng Anh, buộc máy phải là Asset đã khai nguyên giá. |
| Công việc của ca (`cong_viec.py`, Vagabond Viec Ca, v752) | Giao việc tự động theo ca, bộ phận, chức vụ, nhân viên; lặp "Mỗi ngày có ca", "Chọn thứ", "Một lần"; bằng chứng ảnh hoặc video; chặn Ra ca. | Không có kiểu lặp theo tháng hay mỗi N ngày. Hạn tính theo lịch, không theo lần làm thật. Việc gắn một ca nên bỏ lỡ là trôi. |
| Tự động hoá (`viec_tu_dong.py`, Cài đặt lõi tab Tự động hoá) | Sổ đăng ký việc máy soạn sẵn, bật tắt, giờ, hạn, bộ phận nhận; đổ vào Việc cần làm. | Dùng được làm đường nhắc: thêm một dòng việc, không cần cài đặt mới. |
| Việc cần làm (`viec_can_lam.py`) | Gom việc chờ một người, lọc vai ở máy chủ, có nhóm Kho. | Dùng được làm chỗ hiện việc tới hạn. |
| Tin Zalo gom (`tin_gop.py`, v817) | 34 loại tin, nhắc khi tới hạn, lên quản lý sau 1 ngày, lên giám đốc sau 3 ngày (anh chốt 14/12). | Dùng được: thêm một mã tin vào nhóm Kho. |
| Đề nghị chi, Hồ sơ thanh toán | Kế toán duyệt chi như hiện nay. | Dùng được để trả tiền thợ. Không cần đường ghi sổ mới. |
| Báo hỏng, ghi nhiệt độ tủ | Chưa có. | |

## Ba hướng

### A. Chỉ dùng Công việc của ca (không thêm doctype)
- Thêm kiểu lặp "Mỗi N ngày" vào Giao việc tự động. Quản lý tạo một cấu hình "Bảo trì thiết bị" cho bộ phận Kho, mỗi máy là một việc ("Vệ sinh dàn tủ đông bếp Pastry, 30 ngày"), bằng chứng ảnh.
- Gọi thợ, trả tiền: lập Đề nghị chi như hiện nay, ghi tên máy vào diễn giải.
- **Được:** ít code nhất (một kiểu lặp), dùng lại màn đã quen.
- **Mất (thêm sau góp ý Codex):** việc của Công việc của ca luôn vào điểm tháng: `cong_viec.tinh_viec()` cho việc quá hạn chưa làm 0 điểm, `ai_chiu()` chia cho mọi người phải làm theo lịch, `diem_thang()` đưa vào điểm trung bình tháng, không phụ thuộc công tắc chặn Ra ca hay phạt. Việc chờ thợ, kéo sang ca khác sẽ kéo điểm nhân viên xuống. Muốn dùng A phải chốt thêm "việc bảo trì có tính điểm KPI không" và sửa phần điểm, nên A không còn là "chỉ thêm một kiểu lặp".
- **Mất:** không có danh sách máy; không biết lần vệ sinh thật gần nhất (hạn tính theo lịch, ngày đó kho nghỉ thì việc trôi sang chu kỳ sau); không có báo hỏng; không cộng được chi phí theo máy; việc dài như vệ sinh dàn nóng bị đưa vào chặn Ra ca của một ca.

### B. Sổ thiết bị gọn, nhắc qua đường sẵn có (khuyên)
- **Hai doctype nhỏ:** `Vagabond Thiet Bi` (một dòng một máy) và nhật ký `Vagabond Bao Tri`. Ô: tên máy, loại (chip: Tủ đông, Tủ mát, Máy lạnh, Khác), điểm đặt, chỗ đặt, chu kỳ vệ sinh (ngày, mặc định theo loại), thợ quen (ô chọn có tìm nhà cung cấp), ảnh máy, liên kết Tài sản nếu kế toán đã khai (không bắt buộc), trạng thái Đang chạy, Đang hỏng, Ngưng dùng.
- **Nhật ký** là doctype riêng `Vagabond Bao Tri` (không phải bảng con): mỗi lần ghi là một bản ghi chèn độc lập nên hai người ghi cùng lúc không đè nhau, lọc chi phí theo tháng trên mọi máy dễ. Hạn, lần vệ sinh cuối, trạng thái Đang hỏng đều TÍNH từ nhật ký (một nguồn), không lưu trùng trên máy. Mỗi bản ghi là một lần: Vệ sinh (ảnh trước, ảnh sau), Báo hỏng (ảnh, mô tả, người báo), Đã sửa (thợ, chi phí, liên kết Đề nghị chi). Hạn kế tiếp = lần vệ sinh xong gần nhất + chu kỳ, nên bỏ lỡ không bị trôi mà thành quá hạn và bị nhắc lên.
- **Nhắc:** thêm một dòng "Bảo trì thiết bị" vào sổ Tự động hoá (bật tắt, giờ nhắc). Máy tới hạn hoặc đang hỏng hiện trong Việc cần làm của Kho, tin Zalo gom vào tin sáng Kho 06:00; quá 1 ngày lên quản lý, quá 3 ngày lên giám đốc theo luật nhắc anh đã chốt.
- **Báo hỏng:** dán tem QR lên từng máy, ai đăng nhập app quét là mở đúng máy, chụp ảnh, ghi một câu. Kho nhận việc ngay.
- **Chi phí:** không có đường ghi sổ mới. Tiền thợ vẫn qua Đề nghị chi, kế toán duyệt như cũ; nhật ký chỉ liên kết phiếu đó để cộng chi phí theo máy, theo năm.
- **Màn:** một màn "Thiết bị" trong nhóm Kho: ba hàng chip (Quá hạn, Sắp tới hạn, Đang hỏng, Tất cả có đếm; điểm đặt; loại máy), chip trạng thái trên từng dòng, ô tìm; chi tiết máy có nhật ký và tổng chi phí năm.
- **Được:** đủ bốn phần quy trình chuẩn của phần mềm quản lý bảo trì (danh mục, lịch phòng ngừa, báo hỏng, chi phí) mà chỉ thêm hai doctype nhỏ, không đụng điểm tháng của Công việc của ca, dùng lại Việc cần làm, Tự động hoá, tin Zalo, Đề nghị chi.
- **Mất:** kho phải khai danh sách máy một lần (ước 15 đến 30 máy, khoảng 30 phút).

### C. Asset Maintenance chuẩn của ERPNext
- Mỗi máy phải là một Asset đã khai (Item tài sản, nhóm tài sản, nguyên giá, ngày dùng), bật "Maintenance Required", lập Maintenance Team, lịch theo Asset Maintenance Task; sửa bằng Asset Repair.
- **Được:** có sẵn trong ERPNext, không viết doctype.
- **Sửa sau góp ý Codex (đọc mã lõi version-16):** khai Asset KHÔNG bắt buộc khấu hao. Asset "Existing Asset" tắt `calculate_depreciation` thì không có lịch khấu hao, không liên kết chứng từ mua thì không ghi sổ. Asset Repair chỉ ghi sổ khi tích `capitalize_repair_cost`. Nên C không tự sinh bút toán.
- **Mất:** vẫn phải có cho từng máy: Item tài sản, nhóm tài sản, Location, nguyên giá (tủ cũ không ai nhớ giá), Asset đã submit; Asset Maintenance bắt buộc Maintenance Team và giao từng việc cho một User trong nhóm (ra ToDo của Desk, không ra Việc cần làm của app, không ra tin Zalo); Asset Maintenance Log, Asset Repair chỉ có trên Desk tiếng Anh, nhân viên kho không dùng; báo hỏng bằng QR, nhắc Zalo, màn app vẫn phải tự viết. Danh mục máy lại lẫn vào sổ tài sản của kế toán. Thực tế nặng hơn B, chỉ đỡ được phần lịch.

## Nhiệt độ tủ hằng ngày
Không cần code: quản lý tạo trong Giao việc tự động (Công việc của ca) việc "Chụp nhiệt kế tủ đông, tủ mát" cho ca mở cửa, bằng chứng ảnh. Nếu sau này gắn cảm biến thì tính tiếp.

## Phạm vi code nếu anh chọn B (một PR)
- Doctype `Vagabond Thiet Bi`, `Vagabond Bao Tri`; phép thuần tính hạn, trạng thái, chip (ca kiểm khung: 28/02, cuối tháng, chưa từng vệ sinh, chu kỳ 0 hay trống, máy Ngưng dùng không nhắc).
- Hàm whitelist: danh sách, chi tiết, khai máy, ghi vệ sinh, báo hỏng, ghi đã sửa (khoá theo máy khi ghi nhật ký, đọc lại sau khoá).
- Một dòng `bao_tri_thiet_bi` trong sổ `viec_tu_dong.VIEC`, một mục trong `viec_can_lam`, một mã tin trong `tin_gop` nhóm Kho, mặc định TẮT tới khi kho khai xong máy.
- Màn Thiết bị (danh sách, chi tiết, form khai, ghi vệ sinh có hai ô ảnh, báo hỏng) theo cổng giao diện E2; tem QR in từ chi tiết máy.
- Quyền: Kho, quản lý cửa hàng, giám đốc sửa; mọi nhân viên đăng nhập được báo hỏng; kế toán xem chi phí.
- Không bản vá dữ liệu cũ, không đường ghi sổ mới.

## Câu hỏi cho anh
1. Chọn A, B hay C (khuyên B).
2. Chu kỳ vệ sinh mặc định: tủ đông 30 ngày, tủ mát 30 ngày, máy lạnh 60 ngày (dàn lạnh) và 90 ngày (dàn nóng)? Kho sửa từng máy được.
3. Báo hỏng gửi ai ngoài Kho: quản lý cửa hàng của điểm đó?

## Anh đã chốt (16/12/2026)
1. Hướng B.
2. Tủ đông, tủ mát 30 ngày; máy lạnh tách dàn nóng: loại Máy lạnh (dàn lạnh) 60 ngày, loại Dàn nóng 90 ngày, khai thành hai dòng, mỗi dòng một tem QR.
3. Báo hỏng gửi Kho và nhóm Zalo của bộ phận dùng máy.
