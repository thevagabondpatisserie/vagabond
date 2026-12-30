# Phiếu thưởng, phiếu phạt trong Nhân sự (bàn, 30/12/2026)

Anh Việt hỏi 30/12/2026: Nhân sự trên app chưa có phiếu thưởng, phiếu phạt như iPOS. Tài liệu này chưa có mã.

## iPOS HRM đang có gì
Nguồn: [phiếu cộng tiền, phiếu trừ tiền](https://hrmdoc.ipos.vn/knowledge-base/congtrutien/), [cấu hình tính lương](https://hrmdoc.ipos.vn/knowledge-base/toi-muon-cau-hinh-tinh-luong-thi-lam-nhu-the-nao/).
- Hai loại phiếu: cộng tiền (thưởng) và trừ tiền (phạt, phạt trang phục, trừ khác). Có mẫu mức cố định khai sẵn.
- Ô nhập: nhân viên (nhiều người), kỳ lương, số tiền hoặc phần trăm lương, ghi chú, ảnh. Nhân viên thấy ghi chú, ảnh trên app.
- Phạt tự động: đi muộn, về sớm, nghỉ không phép, quên Vào ca hoặc Ra ca, không xong việc.

## App đang có gì
| Phần | Có | Thiếu |
|---|---|---|
| Thưởng | Đề nghị chi, loại Thưởng nhân viên (`ttnb_thuong.py`): giám đốc duyệt, cộng vào cột Tiền thưởng của tệp tính lương | Không có lối vào từ Nhân sự; nhân viên không thấy phiếu của mình |
| Phạt | Công việc của ca tính số lần, số tiền vi phạm (`cong_viec.diem_thang`), chỉ nằm ở tệp Excel điểm việc | Không có phiếu, không ai duyệt, không vào tệp tính lương |

PR 1302 soạn nháp phiếu thưởng qua đúng loại Thưởng nhân viên nên không trùng với đề xuất này.

## Luật
- Bộ luật Lao động 2019, Điều 127 khoản 2: cấm phạt tiền, cắt lương thay việc xử lý kỷ luật.
- Nghị định 283/2026/NĐ-CP, Điều 25: công ty vi phạm bị phạt 40 tới 80 triệu đồng và phải trả lại tiền ([tóm tắt](https://luatvietnam.vn/tin-van-ban-moi/tru-luong-nhan-vien-di-lam-muon-doanh-nghiep-bi-phat-den-trieu-dong-186-114026-article.html)). Đọc qua bài tóm tắt, chưa đối chiếu văn bản gốc.
- Điều 104: thưởng theo mức hoàn thành công việc, theo quy chế thưởng công bố công khai tại nơi làm việc, sau khi tham khảo tổ chức đại diện người lao động nếu có. Giảm thưởng theo quy chế là chỗ hợp lý, nhưng quy chế phải có trước ngày áp dụng.
- Bồi thường làm hư tài sản (Điều 102, 129) là việc khác, có thủ tục riêng. Không gộp vào phiếu phạt.
- Đã chốt 08/12/2026: vi phạm chỉ trừ vào thưởng, KPI, không trừ lương.

## Phương án đề nghị
1. Không màn mới. Mở rộng Biến động nhân sự (`/bien-dong-nhan-su`): đã là nơi quản lý đề xuất, Kế toán hoặc giám đốc duyệt, đổ vào tệp tính lương. Thêm hai lối: Phiếu thưởng, Phiếu phạt.
2. Phiếu thưởng mở đúng form Thưởng nhân viên đang có. Danh sách ở Biến động nhân sự hiện thêm các phiếu thưởng, không chép dữ liệu sang chỗ thứ hai.
3. Phiếu phạt: người, ngày, lỗi theo danh mục khai sẵn mức, ảnh, ghi chú. Quản lý lập, Kế toán hoặc giám đốc duyệt. Nhân viên nhận thông báo riêng, xem phiếu của mình và gửi ý kiến.
4. Tiền: tổng phạt đã duyệt của tháng chỉ trừ vào Tiền thưởng của chính tháng đó, tối đa bằng tiền thưởng. Phần dư bằng 0, không trừ lương, không chuyển sang tháng sau. Không trừ vào hoa hồng, vì hoa hồng có thể bị coi là tiền lương.
5. Tính số trừ một lần lúc chốt kỳ công, dưới cùng khoá mà `ttnb_thuong.cua_thang(khoa=True)` đang giữ. Tệp tính lương có cột Tiền thưởng, Trừ thưởng, Thưởng còn nhận.
6. Máy soạn nháp từ dữ liệu đã có: vi phạm Công việc của ca, đi muộn không có đơn được duyệt, nghỉ không phép, quên Ra ca. Người chỉ duyệt hoặc bỏ. Một sự việc chỉ ra một phiếu.
7. Máy soạn sẵn quy chế thưởng một trang để công bố trước khi bật phần trừ tiền.

## Chi phí
Phiếu phạt không làm phát sinh khoản chi. Màn hiện tổng thưởng đã duyệt của tháng để giám đốc thấy trước khi duyệt thêm.
Nếu muốn có khoản thưởng nội quy hằng tháng để trừ dần: 100.000 đ một người, khoảng 65 người, tối đa khoảng 6.500.000 đ một tháng.

## Câu hỏi cho bên rà
1. `bien_dong_ns.ds` ghép thêm phiếu của `de_nghi_chi` thì quyền xem theo bộ phận có hở số tiền thưởng của người ngoài phạm vi không?
2. Phiếu phạt nên là loại thứ ba của Vagabond Bien Dong NS hay doctype riêng? Luật "mỗi người một phiếu đang mở" và `ap_den_han` không hợp với phiếu phạt.
3. Trừ lúc chốt kỳ có lệch giữa bản đã chốt, bản gửi lại và phiếu duyệt muộn không?
4. Quên Ra ca đã bị 0 công ở PR 1264. Soạn thêm phiếu phạt cho cùng sự việc có phải phạt hai lần không?
5. Có cách nào đơn giản hơn không?
