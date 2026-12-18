# Đề xuất: nâng màn Thêm máy và các ý còn thiếu cho Thiết bị và bảo trì (17/12/2026)

## Tóm tắt nghiệp vụ
- **Vấn đề:** anh Việt mở màn Thêm máy (Kiểm kê > Thiết bị và bảo trì, đã deploy từ PR 804) và thấy hai chỗ chưa đúng. Một là chỉ có một ô ảnh, Kho phải tự gõ hãng, model, công suất, bảo hành vào Ghi chú. Hai là "Bộ phận dùng máy" chỉ có 3 chip cứng Cửa hàng, Bếp, Kho, trong khi phân hệ Nhân sự đã khai bộ phận thật (Bếp Pastry, Bếp Baker, Pha chế, Thu ngân, Kho, ...).
- **Việc sẽ làm:** hai ô ảnh (ảnh máy, ảnh tem); app đọc tem bằng AI rồi điền sẵn tên máy, hãng, model, công suất, số seri, hạn bảo hành để người thêm máy xem lại và sửa. Bộ phận dùng máy lấy đúng danh sách bộ phận của Nhân sự, qua MỘT hàm chung cho mọi màn.
- **Kết quả sẽ thấy:** Kho chụp 2 tấm ảnh, xem lại vài ô đã điền sẵn, bấm Lưu. Chọn bộ phận bằng ô chọn có tìm, đúng tên bộ phận như màn Chấm công, Xếp lịch.
- **Anh cần quyết:** các ý thêm ở mục 4 (làm ý nào, ý nào để sau) và cách gửi tin Zalo theo bộ phận ở mục 2.3.

Tài liệu này để chốt hướng với Codex và anh, chưa có code.

## 1. Hai ô ảnh và đọc tem

### 1.1 Màn
- Hàng ảnh trên cùng đổi thành hai ô cạnh nhau: **Ảnh máy** (như hiện tại) và **Ảnh tem** (tem nhãn sau lưng hoặc trong cửa tủ, máy lạnh dán trên dàn).
- Chụp xong ảnh tem: app hiện "Đang đọc tem..." rồi điền các ô còn trống. Ô do máy điền có viền xanh và dòng nhỏ "Máy đọc từ tem, xem lại" (giống ô AI điền ở thẻ Tạo đơn, v760), người sửa tay thì mất viền.
- Không ghi đè ô người đã gõ. Đọc lỗi hoặc tem mờ: một câu "Không đọc được tem, gõ tay giúp em" và form vẫn lưu được.
- Ô mới trong form (thay phần "hãng, công suất, bảo hành" đang phải gõ vào Ghi chú): **Hãng**, **Model**, **Số seri**, **Công suất** (chữ tự do, ví dụ "1.5 HP", "350 W"), **Bảo hành tới** (ngày). Tên máy vẫn là ô riêng; máy đọc được thì gợi ý "Tủ đông Sanaky VH-xxx".

### 1.2 Máy chủ
- Một hàm whitelist `bao_tri.doc_tem(anh_tem)`: đọc tệp đã tải lên (ảnh đã thu nhỏ ở điện thoại như Đọc sổ công thức), gửi mô hình rẻ đọc được ảnh, trả JSON các ô. Không ghi gì vào sổ; ghi chỉ xảy ra khi người bấm Lưu.
- Mô hình: dùng đúng đường của `doc_so_cong_thuc.py` (Haiku, qua `mo_hinh_ai.goi`, tính vào trần chi AI với mã việc riêng `doc_tem_may`). Đề xuất gom hằng `MO_HINH_DOC` của Đọc sổ công thức thành một hằng chung `mo_hinh_ai.MO_HINH_DOC_ANH` cho cả hai, để đổi mô hình rẻ ở một chỗ.
- Đầu ra AI là đầu vào không tin được: lọc qua phép THUẦN `chuan_tem(d)` (cắt độ dài, ngày bảo hành hợp lệ, bỏ chuỗi lạ) rồi mới trả về màn; khi Lưu vẫn qua `chuan_may` như hiện tại.
- Ảnh tem không chứa dữ liệu cá nhân, khác ảnh CCCD (ở hồ sơ nhân sự đã chốt không gửi ảnh ra ngoài).
- Ca kiểm: `chuan_tem` với JSON thiếu, thừa, ngày sai, chuỗi dài; ca chốt màn không ghi đè ô người đã gõ; ca chốt không có hằng tên mô hình ở chỗ khác.

### 1.3 Doctype
- `Vagabond Thiet Bi` thêm: `anh_tem`, `hang`, `model`, `so_seri`, `cong_suat`, `bao_hanh_toi`. Có `insert_after`, đẩy mốc `modified`.
- Máy đã khai trước bản này: các ô mới để trống, không cần bản vá dữ liệu.

## 2. Bộ phận dùng máy lấy từ Nhân sự

### 2.1 Hiện trạng: danh sách bộ phận đang được đọc ở nhiều chỗ
Đọc main 091292f: ít nhất 9 chỗ tự gọi `frappe.get_all("Department", filters={"disabled": 0, "is_group": 0}, ...)` hoặc tương đương: `moi_nhan_vien.py`, `cong_viec.py` (2 chỗ), `tuyen_dung.py`, `chuyen_ho_so.py`, `bien_dong_ns.py`, `cham_cong.py`, `bo_phan_ns.py`, `nguoi_dung.py`. Mỗi chỗ tự bỏ đuôi " - TV" bằng `_ten_bp` riêng (onboard, tuyen_dung, ...). Thêm hai nguồn cứng khác: `bao_tri.BO_PHAN_DUNG` (3 chip) và `phien_ban_app.NHOM_BO_PHAN` (bản đồ bộ phận sang nhóm bản tin).

### 2.2 Đề xuất
- Một hàm chung, ví dụ `vagabond/bo_phan_chung.py`:
  - `ds_bo_phan(ca_ngung=False)` trả `[{ma, ten, khoi}]`: Department không phải nhóm, chưa tắt, tên ngắn qua `bo_phan_nguoi.ten_ngan_bo_phan`, khối là Department cha;
  - `ma_hop_le()` trả tập mã Department chọn được, để đường lưu truyền vào phép THUẦN `chuan_may(d, diem_co, bo_phan_co)` giống `diem_co` hiện nay (Codex P1 #846: phép thuần không tự đọc Frappe, `thu_bao_tri_838` vẫn chạy không cần Frappe).
- Màn Thêm máy: ô "Bộ phận dùng máy" thành ô chọn có tìm (hơn 8 lựa chọn). Bỏ `BO_PHAN_DUNG`.
- Doctype (Codex P2 #846): `bo_phan_dung` của `Vagabond Thiet Bi` đang là Select 3 giá trị; đổi thành Link `Department` để lưu được mã mới và để đổi tên bộ phận ở màn Bộ phận (`bo_phan_ns._luu`, rename_doc) tự cập nhật máy.
- Máy cũ (Codex P2 #846: không xoá thông tin còn biết chắc): thêm ô `bo_phan_cu` giữ nguyên "Cửa hàng"/"Bếp"/"Kho". Bản vá chạy một lần chép giá trị cũ sang `bo_phan_cu` TRƯỚC khi đổi kiểu ô; "Kho" khớp đúng một Department thì điền luôn, còn lại để `bo_phan_dung` trống và đưa vào Việc cần làm của Kho "chọn bộ phận cho N máy". Trong lúc chờ, tin báo hỏng, quá hạn vẫn đi theo `bo_phan_cu` như hiện nay; chỉ thôi dùng `bo_phan_cu` khi máy đã có Department.
- Ghi luật: thêm một dòng vào `docs/nghiep-vu/quy-tac-da-chot.md` và `docs/van-hanh-agent/quy-uoc-code.md`: "Bộ phận (phòng ban) luôn lấy từ Department của Nhân sự qua `bo_phan_chung`, không hard-code danh sách bộ phận". Ca kiểm chốt: trong mã mới không còn `get_all("Department"` ngoài `bo_phan_chung` (cho phép danh sách cũ đang chờ chuyển, giảm dần).
- Chuyển 9 chỗ cũ sang hàm chung: đề xuất làm trong PR này phần `bao_tri`, các chỗ khác chuyển dần trong PR riêng để không đụng nhiều mảng cùng lúc (Codex góp ý thứ tự).

### 2.3 Tin Zalo theo bộ phận (cần chốt)
Hiện máy hỏng gửi 3 mã tin cứng: `bh_bao_tri` (Cửa hàng), `bep_bao_tri` (Bếp), `kho_bao_tri` (Kho). Khi bộ phận là Department thật, cần biết bộ phận nào gửi nhóm Zalo nào. Ba cách:
- **(a) Theo khối của cây Department** (Khối sản xuất -> nhóm Bếp, Khối kinh doanh -> nhóm Bán hàng, còn lại -> Kho). Codex P2 #846: không làm được chắc chắn, vì màn Bộ phận tạo Department không có cha, còn cây ba khối trong `bo_phan.py` là cây Cost Center, không phải Department.
- **(b) Thêm ô "Nhóm Zalo nhận tin" trên màn Bộ phận** (Cài đặt chấm công > Bộ phận, `bo_phan_ns.py`), một nguồn cho mọi tính năng cần báo theo bộ phận. Thêm một ô người phải điền.
- **(c) Giữ 3 mã tin, gửi cả cho người thuộc bộ phận đó qua Zalo cá nhân.** Nhiều tin hơn.
Sau góp ý Codex, em khuyên **(b)**: mỗi bộ phận chọn một trong các nhóm Zalo nhận tin đã có (Bán hàng, Bếp, Kho, ...), chọn sẵn theo tên khi bản vá chạy (Bếp ... -> nhóm Bếp, Kho -> Kho, Pha chế/Thu ngân/Phục vụ/Sales -> Bán hàng); bộ phận chưa chọn thì gửi nhóm Kho. Hàm chung `bo_phan_chung.nhom_tin(ma)` để tính năng khác dùng lại.

## 2b. Nút Báo máy hỏng trong mục Kiểm kê (anh Việt chốt 17/12)
- Hiện nút Báo hỏng chỉ có trong trang chi tiết từng máy (quét tem QR hoặc vào Thiết bị và bảo trì rồi bấm máy). Máy chưa dán tem thì nhân viên khó tìm.
- Thêm ô **Báo máy hỏng** ngay trong mục Kiểm kê, cạnh ô Thiết bị và bảo trì, ai cũng thấy. Bấm vào: chọn điểm (mặc định điểm đang chấm công), chọn máy bằng ô chọn có tìm có ảnh máy, rồi vào đúng form Báo hỏng đang có. Không thêm đường ghi mới.

## 3. Đã có sau v838 (để không đề xuất trùng)
Sổ máy, chu kỳ vệ sinh theo loại (tủ 30, máy lạnh 60, dàn nóng 90), nhật ký Vệ sinh/Báo hỏng/Đã sửa có ảnh trước, sau, báo hỏng qua tem QR, nhắc tin sáng Kho, lên quản lý 1 ngày, giám đốc 3 ngày, thợ quen (nhà cung cấp), chi phí sửa nối Đề nghị chi, chi phí năm theo máy, nhiệt độ tủ ghi bằng Công việc của ca.

## 4. Ý còn thiếu (bàn với Codex, chờ anh chọn)
1. **Nhắc bảo hành:** có ô Bảo hành tới thì báo hỏng lúc còn bảo hành hiện dòng đỏ "Còn bảo hành tới 03/2027, gọi hãng trước khi gọi thợ" kèm số seri, model để đọc cho tổng đài. Nhắc Kho 30 ngày trước khi hết bảo hành để vệ sinh, kiểm một lần.
2. **Tủ hỏng thì cứu hàng:** báo hỏng tủ đông, tủ mát thì hỏi "Trong tủ còn hàng không?"; có thì đẩy việc "Chuyển hàng sang tủ khác" cho bộ phận dùng máy, hàng hư ghi bằng phiếu xuất huỷ như hiện nay với lý do "Tủ hỏng" (không thêm đường ghi sổ mới).
3. **Thời gian chết:** tính giờ từ Báo hỏng tới Đã sửa, hiện trên dòng máy và cộng theo năm; máy hỏng quá 2 lần trong 90 ngày thì gắn chip "Hay hỏng".
4. **Gợi ý thay máy:** chi phí sửa trong 12 tháng vượt 50% giá mua (lấy từ Tài sản nếu đã nối, hoặc ô giá mua) thì hiện "Cân nhắc thay máy" cho giám đốc.
5. **Thêm loại máy bếp:** lò nướng, máy trộn, máy pha cà phê (thay lọc nước, xả cặn), máy làm đá, máy rửa chén. Loại máy hiện là 5 chip cứng; đề xuất để danh sách loại và chu kỳ mặc định trong Cài đặt bảo trì để Kho tự thêm.
6. **Việc định kỳ khác ngoài vệ sinh:** thay lọc nước, bơm gas, kiểm gioăng cửa. Mỗi máy có thể có hơn một lịch (chu kỳ riêng). Đây là đổi cấu trúc (hiện mỗi máy một chu kỳ), nên chỉ làm nếu anh thấy cần.
7. **Danh sách bước vệ sinh theo loại máy:** khi bấm Vệ sinh, hiện 4 tới 6 bước (ngắt điện, xả đá, lau gioăng, vệ sinh dàn ngưng, chụp ảnh dàn) để người mới làm đúng; không bắt tích từng bước.
8. **In tem QR hàng loạt** cho các máy chưa dán tem, khổ tem nhỏ, một tờ A4 nhiều tem.
9. **Thợ đến quét QR:** thợ ngoài quét tem, ghi "Đã sửa" kèm ảnh không cần tài khoản (giống form khách tự điền qua link riêng). Rủi ro: link công khai, phải có hạn và chỉ ghi được một lần.

Em khuyên làm ngay trong PR này: phần 1, phần 2, ý 1, ý 2, ý 3. Để sau: ý 4, 5, 7, 8. Hỏi lại khi cần: ý 6, 9.

## 5. Câu hỏi cho Codex
- Gom bộ phận: tên hàm, chỗ đặt, phạm vi chuyển các chỗ cũ trong PR này hay PR sau; ca kiểm chốt "không còn tự gọi Department" có khả thi không với 9 chỗ cũ.
- Đổi dữ liệu cũ "Cửa hàng"/"Bếp" sang Department: có cách nào an toàn hơn để trống và nhắc Kho chọn lại không.
- Tin Zalo theo bộ phận: (a), (b) hay (c).
- Đọc tem: rủi ro chi phí, ảnh nặng, mô hình trả sai định dạng; nên đọc ngay lúc chụp hay khi bấm nút "Đọc tem".
- Ý còn thiếu ở mục 4 có gì sai với cách Kho, Bếp làm thực tế, và còn thiếu gì nữa.
