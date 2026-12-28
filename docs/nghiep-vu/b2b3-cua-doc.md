# B2b.3: cửa đọc kho, sản xuất và mua hàng

Bảng quyền chỉ tác động ô trong `O_THU_DUOC` và ảnh chụp đã áp dụng. Chưa áp dụng hoặc ô ngoài ảnh chụp giữ kết quả, lỗi và truy vấn nghiệp vụ cũ, chỉ đọc dấu một lần mỗi yêu cầu. Quyền thao tác vẫn lấy từ vai cũ. Màn mới: không.

| Ô | Cửa và ranh giới |
|---|---|
| STOCK | `tra_ton.ton_kho`, `chi_tiet_ma` chặn khi thu ô. Mọi người đăng nhập đã có quyền đọc cũ: giữ mọi kho, ảnh và giá trị theo vai cũ, không có nhánh thêm ô hay cửa ảnh mới. |
| NHANDC | `xuat_kho.hang_chuyen_ve` chặn khi thu ô; có ô giữ đúng kho phụ trách. Chưa khai kho vẫn nhận lời nhắc cũ. Không đổi cửa nhận hàng. |
| TONCHANG | `ton_chang.ton_theo_chang` chặn khi thu ô; có ô giữ mọi kho và tổng cũ. Việc cần làm dùng lõi không whitelist. Lập phiếu vẫn theo vai quản lý sản xuất. |
| NBANH | Các cửa đọc nhận bánh gác NBANH; người thêm ô chỉ đọc điểm cùng công ty, không dò máy in, nhận hoặc sửa. Sáu thao tác dùng lõi cũ. |
| XKH, XKD | Danh sách, chi tiết và tab huỷ kiểm mã ô cố định theo loại phiếu. Kiểm loại thật và công ty trước chi tiết. Bộ chọn và đường ghi giữ vai cũ. |
| XKNB, XKPV | Chỉ phiếu nội bộ hoặc phục vụ bán hàng đúng loại; người thêm ô đọc cùng công ty, che tiền và ghi chú. Bảng đếm kiểm kho trước tồn. |
| XKTRA | Phiếu trả, phiếu nhập nguồn và lượng đã trả cùng công ty. Không mở trả hàng. |
| XKSI | Chỉ phiếu giao không phải phiếu trả, cùng công ty. Chọn từng trường, che liên hệ, hợp đồng và tiền; không lập giao hàng. |
| KHSX | `ke_hoach_sx.xem`, `ds_phieu`, `ton_dong`, `tinh_hinh_giu_cho` gác KHSX. Người thêm ô chỉ đọc kế hoạch, yêu cầu nguồn và tồn thuộc công ty; không lập, giữ chỗ hoặc tạo lệnh. |
| INGIAY | Tám cửa danh mục, tóm tắt và xuất giấy gác INGIAY. Lõi công thức và kết xuất không whitelist; người thêm ô đọc công thức, yêu cầu sản xuất và danh mục mua có căn cứ cùng công ty. Không đổi công thức hoặc phiếu nguồn. |
| BILLBEP | `in_bep.danh_sach` chỉ đọc bill có yêu cầu sản xuất cùng công ty cho người thêm ô; che người liên hệ và lời tự do, không có nút in lại. Tiến trình máy in, nhận việc và ghi kết quả không gác ô. |
| CTBOM | Danh sách, chi tiết, lịch sử, bản đã xoá, nhật ký, bánh trong hộp và Excel gác CTBOM. Người thêm ô đọc công thức cùng công ty; giá vốn, đơn giá và nội dung lịch sử tự do được che, kể cả Excel. Lõi BOM cho sản xuất không gác ô. |
| DXCT | Sáu cửa đọc gác DXCT; người thêm ô chỉ đọc phiếu của người lập có đúng một công ty nhân sự, BOM gốc phải cùng công ty. Phiếu mới chưa có BOM gốc chưa đủ căn cứ để đọc thêm. DTO chọn từng trường, không tính giá hoặc ghi bù. Ảnh qua `tai_anh` nhận mã phiếu và vị trí, kiểm quan hệ File. Chụp sổ, gọi AI, lập và duyệt giữ vai cũ. |
| TIEC | Danh sách, chi tiết và lãi lỗ gác TIEC. Người thêm ô chỉ đọc hợp đồng có chứng từ cùng công ty, không có chứng từ khác công ty; che liên hệ, lãi lỗ và giá trị xuất. Không mở xuất kho. |
| GOMMUA | `gom_mua.ds`, `tim_ncc` gác GOMMUA. Yêu cầu, đơn mua gộp và đơn đặt tay tính trong cùng công ty; người thêm ô chỉ xem số lượng, không giá, công nợ hoặc chốt đơn. Lõi gom dùng chung không gác ô. |
| KHMUA | `ke_hoach_mua.xem`, `xuat_excel` gác KHMUA. Dự bán và sản lượng mùa dùng chung như KBM; BOM, tồn kho, đơn mua và yêu cầu chờ lọc công ty trước tính. Người thêm ô không thấy giá cả Excel, không sửa dự bán, hao hoặc lập yêu cầu. Vai Sales cũ vẫn chỉ thấy Dự bán. |
| PO | Để ngoài `O_THU_DUOC`. Đã thử cửa ZIP kiểm đơn, công ty và từng File bằng `thu_quyen_b2b3_2.thu_zip_theo_quan_he`; `bao_gia_mua.tai_bo` vẫn nén nguyên báo giá/hợp đồng chứa giá và số tài khoản. Quan hệ tệp không đủ bảo đảm che nội dung. Danh sách, chi tiết và gọi AI giữ quyền cũ. |

## Giới hạn

- Vai đọc cũ giữ phạm vi cũ, kể cả dữ liệu nhiều công ty. STOCK, TONCHANG và NHANDC không có người chỉ được thêm ô vì máy chủ cũ cho mọi người đăng nhập đọc.
- Người thêm ô kho chỉ tải ảnh qua cửa hẹp theo phiếu, món và quan hệ File. Không đổi quyền tệp có sẵn.
- Kế hoạch và giấy bếp không trả ảnh danh mục riêng tư cho người chỉ được thêm ô. Đề xuất thiếu BOM gốc hoặc người lập không có một công ty rõ ràng không được đọc thêm.
- Công bố 18 ô trong đợt B2b.3; PO chờ cách cung cấp hồ sơ đã che thông tin tài chính, không đổi quyền tệp gốc.
- Bộ nhớ màn xuất kho giữ nguyên khi chưa áp dụng; chỉ nạp lại cấu hình theo ô khi bảng có hiệu lực.

## Kiểm

- Ca khung `thu_quyen_b2b3_1.py`, `thu_quyen_b2b3_2.py` so nền có dữ liệu, thu/thêm ô, phạm vi công ty, quyền ghi và lõi dùng chung.
- [Kiểm kê cửa](../../vagabond/khung/kiem_thu/cua_doc_b2b3.json) quét mã màn thật; ca tự chép nguồn tạm để kiểm API chưa khai.
- [Ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b3.py) dựng chứng từ giả trong giao dịch, kiểm đọc, từ chối thao tác và số chứng từ, kho, GL không đổi.
- Ca hành vi `quyen_b2b3.cjs`, `quyen_b2b3_2.cjs` dùng app thật và đếm số lượt gọi khi mở hai lần.
- Đột biến: `PYTHONPATH=/tmp/chanreq:. python3 -B cong_cu/dot_bien_b2b1.py --b2b3`.
